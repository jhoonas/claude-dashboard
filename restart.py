"""Restart the dashboard server and bring back the sessions that were open in its built-in terminal.

    pythonw restart.py

1. notes which sessions are open in the app,
2. ends them the gentle way (Ctrl+C twice, like the close button), so Claude saves cleanly,
3. stops the server and starts it again with the current code,
4. resumes those sessions in the app again (`claude --resume <id>`).
A turn Claude was in the middle of is interrupted; type "continue" in that session.
Writes what it did to data/restart.log.
"""
import json
import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

APP = Path(__file__).resolve().parent
PORT = int(os.environ.get('CLAUDE_DASHBOARD_PORT', '7865'))
BASE = f'http://127.0.0.1:{PORT}'
LOG = APP / 'data' / 'restart.log'
NO_WINDOW = 0x08000000
DETACHED = 0x00000008 | 0x00000200            # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
BREAKAWAY = 0x01000000                        # CREATE_BREAKAWAY_FROM_JOB


def log(msg: str) -> None:
    LOG.parent.mkdir(exist_ok=True)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(time.strftime('%Y-%m-%d %H:%M:%S ') + msg + '\n')


def api(path: str, body: dict | None = None, timeout: float = 10):
    req = urllib.request.Request(BASE + path, None if body is None else json.dumps(body).encode(),
                                 {'Content-Type': 'application/json', 'X-Dashboard': '1'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def port_open() -> bool:
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(('127.0.0.1', PORT)) == 0


def server_pid() -> int | None:
    """The process listening on the dashboard port, if it is a Python process."""
    out = subprocess.run(['netstat', '-ano', '-p', 'TCP'], capture_output=True, text=True, creationflags=NO_WINDOW).stdout
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 5 and parts[1] == f'127.0.0.1:{PORT}' and parts[3] == 'LISTENING':
            pid = int(parts[4])
            name = subprocess.run(['tasklist', '/FI', f'PID eq {pid}', '/FO', 'CSV', '/NH'], capture_output=True, text=True,
                                  creationflags=NO_WINDOW).stdout.split(',')[0].strip('"').lower()
            return pid if name in ('python.exe', 'pythonw.exe') else None
    return None


def start_server() -> None:
    exe = Path(sys.executable)
    pyw = exe.with_name('pythonw.exe')
    cmd = [str(pyw if pyw.exists() else exe), str(APP / 'server.py'), '--no-browser']
    try:
        subprocess.Popen(cmd, cwd=APP, creationflags=DETACHED | BREAKAWAY, close_fds=True)
    except OSError:                           # the job we run in may not allow breaking away
        subprocess.Popen(cmd, cwd=APP, creationflags=DETACHED, close_fds=True)


def wait(cond, seconds: float) -> bool:
    end = time.time() + seconds
    while time.time() < end:
        if cond():
            return True
        time.sleep(0.5)
    return cond()


def wait_until_idle(max_hours: float = 3) -> None:
    """--when-idle: hold off while Claude is working in any session in the app."""
    log('waiting until no session in the app is working')
    end, quiet_since = time.time() + max_hours * 3600, None
    while time.time() < end:
        try:
            d = api('/api/sessions')
            in_app = {t['sid'] for t in d['terms'] if t['alive'] and t['sid']}
            busy = [s['title'] for s in d['sessions'] if s['id'] in in_app and (s.get('running') or {}).get('status') not in (None, 'idle')]
        except Exception:
            return
        if busy:
            quiet_since = None
        else:
            quiet_since = quiet_since or time.time()
            if time.time() - quiet_since >= 20:          # idle for 20 s in a row, not just between two tool calls
                return
        time.sleep(3)
    log('still busy after the time limit; restarting anyway')


def main() -> None:
    log('--- restart requested')
    if '--delay' in sys.argv:                 # --delay N: give whoever started it time to finish what they're saying
        time.sleep(float(sys.argv[sys.argv.index('--delay') + 1]))
    if '--when-idle' in sys.argv:
        wait_until_idle()
    try:
        terms = api('/api/sessions')['terms']
    except Exception as ex:
        terms = []
        log(f'server not answering ({ex}); starting it')
    alive = [t for t in terms if t['alive']]
    ids = [t['sid'] for t in alive if t['sid']]
    log(f'open in the app: {len(alive)} ({len(ids)} saved sessions to bring back)')
    try:                                      # before closing anything: can this process run the programs it needs?
        pid = server_pid()
    except OSError as ex:
        log(f'cannot run netstat/taskkill from here ({ex}); nothing was closed. Use settings > restart server')
        return

    for t in alive:                           # gentle end first
        try:
            api('/api/term/close', {'term': t['id']})
        except Exception as ex:
            log(f'close {t["id"]}: {ex}')
    if alive:
        def all_ended():
            try:
                return not any(t['alive'] for t in api('/api/sessions', timeout=5)['terms'])
            except Exception:
                return True
        log('sessions ended' if wait(all_ended, 15) else 'some sessions did not end in time; the server stop ends them')

    def bring_back(why: str) -> None:         # the old server still runs: reopen the sessions there
        log(why)
        if ids:
            try:
                r = api('/api/resume', {'ids': ids, 'where': 'app'}, timeout=30)
                log(f'reopened on the old server: {len(r["opened"])}')
            except Exception as ex:
                log(f'reopening failed too: {ex}')

    try:
        if pid:
            # not /T: this script is itself a child of the server when started from the page
            subprocess.run(['taskkill', '/PID', str(pid), '/F'], capture_output=True, creationflags=NO_WINDOW)
            log(f'stopped server pid {pid}')
        for t in alive:                       # anything that ignored Ctrl+C goes with its own process tree
            subprocess.run(['taskkill', '/PID', str(t['pid']), '/T', '/F'], capture_output=True, creationflags=NO_WINDOW)
    except OSError as ex:
        return bring_back(f'could not stop the server ({ex})')
    if not wait(lambda: not port_open(), 15):
        return bring_back(f'port {PORT} is still in use; the old server keeps running')

    start_server()
    if not wait(port_open, 30):
        log('the new server did not start; see data/server.log')
        return
    log('server started')
    if not ids:
        return
    time.sleep(5)                             # one live-session poll, so the ended sessions count as not running
    try:
        r = api('/api/resume', {'ids': ids, 'where': 'app'}, timeout=30)
        log(f'resumed in the app: {len(r["opened"])}' + (f'; errors: {r["errors"]}' if r['errors'] else ''))
    except Exception as ex:
        log(f'resume failed: {ex}')


if __name__ == '__main__':
    try:
        main()
    except Exception as ex:
        log(f'restart failed: {ex!r}')
