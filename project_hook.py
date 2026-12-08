"""Claude Code hook for dashboard projects (UserPromptSubmit and SessionStart).

The dashboard passes it to the chats it starts (claude --settings data/hooks.json). It asks the dashboard whether
this chat is in a project and, when the project note changed since the chat last got it, adds the note to Claude's
context. It never holds up a prompt: on any failure it prints nothing and exits 0.
Usage (from hooks.json): python project_hook.py <dashboard port>
"""
import json
import os
import sys
import urllib.parse
import urllib.request


def main() -> None:
    port = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].isdigit() else '7865'
    d = json.loads(sys.stdin.buffer.read().decode('utf-8', 'replace') or '{}')
    event = d.get('hook_event_name') or 'UserPromptSubmit'
    q = urllib.parse.urlencode({'sid': d.get('session_id') or '', 'event': event, 'source': d.get('source') or '',
                                'ppid': os.getppid()})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))      # straight to this machine
    with opener.open(f'http://127.0.0.1:{port}/api/project-context?{q}', timeout=2) as r:
        context = json.load(r).get('context')
    if context:
        sys.stdout.write(json.dumps({'hookSpecificOutput': {'hookEventName': event, 'additionalContext': context}}))


try:
    main()
except Exception:
    pass
sys.exit(0)
