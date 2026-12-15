# Claude Dashboard

A local command center for [Claude Code](https://claude.com/claude-code) on Windows. It lists every Claude Code session on your PC, resumes any of them with one click, and runs them in a built-in terminal, so you stop losing track of which folder and session you were working in.

On top of that:
- start tasks with a prompt, model and permissions;
- run 2–4 attempts side by side in git worktrees and keep the best;
- queue prompts, chain tasks ("when this is done, start that") and schedule them;
- get notified when Claude is done or needs you;
- see what each session changed, and have another Claude review it;
- manage background agents, CLAUDE.md, custom agents and skills.

> Unofficial. Not made by or affiliated with Anthropic. Claude is a trademark of Anthropic.

Everything runs locally on `127.0.0.1`. The dashboard reads Claude Code's own files in `~/.claude` and sends none of your data anywhere. The only thing it fetches from the internet is the terminal component (xterm.js), from cdn.jsdelivr.net.

## Requirements

- Windows 10 or 11
- [Claude Code](https://claude.com/claude-code) (`claude` on your PATH)
- Python 3.10 or newer, on your PATH
- Microsoft Edge for the app window (any browser works at <http://127.0.0.1:7865>)
- For the built-in terminal: `pip install pywinpty websockets`
- Optional: git (for parallel attempts), Windows Terminal

## Install

```
git clone https://github.com/jhoonas/claude-dashboard.git
cd claude-dashboard
pip install pywinpty websockets
```

**Open it:** double-click `Claude Dashboard.cmd`, or run `pythonw server.py` and go to <http://127.0.0.1:7865>. The server keeps its own data (pins, names, settings, logs) in `data\`.

## Pin it to the taskbar

1. In **settings** (top right), turn on **Start menu & taskbar shortcut**. This adds **Claude Sessions** to the Start menu.
2. Open the dashboard. Right-click its taskbar button and choose **Pin to taskbar**.
   You can also go to **Start → All apps → Claude Sessions**, right-click it, and choose **Pin to taskbar**.

The pinned icon starts the server if it isn't running, then opens the dashboard window. The window groups under the same icon.

This works by giving the shortcut the taskbar ID Edge uses for the dashboard window (`MSEdge.127.0.0.1_/`). If you mainly use a non-default Edge profile, the window may show up as a separate taskbar button.

## What it shows

- **Session list** (left), in groups:
  - **open**: loose chats running in a terminal (open chats in a project are listed under their project). Green **running** = Claude is working, amber **ready** = Claude is done and it's your turn, amber **needs you** = a permission prompt or question is waiting for your answer.
    - Under each open session: what Claude is doing right now ("editing server.py", "running the tests"), or, when it's your turn, the start of its last reply.
  - **projects**: one row per project (see [Projects](#projects)); click it to show its chats, open ones first. A square on the row shows that one of them is working (green) or done or waiting for you (amber), and the count turns bold when one finished while you weren't looking. Drag chats onto a project to move them in. **+** makes a new project, right-click a project to edit it.
  - **closed**: closed, crashed or lost in a restart, shown in red. Use **reopen all** to bring them back.
  - Everything else: today, yesterday, last 7 days, then one group per month. These and the projects start folded; click one to open it (it stays open). While you search, everything that matches shows.
  - Each row shows the title, the folder, and the status (open sessions) or the time.
- **Resize the list** by dragging its right edge. Double-click the edge for the default width. Drag it all the way left, click **‹** next to the folder picker, or press `Ctrl+B` to hide it. The **›** strip on the left, `Ctrl+B` or `/` brings it back. The width and hidden state are remembered.
- **Search and folder picker** above the list. Search covers titles, prompts and folder paths, and from 3 characters on also everything you and Claude said in every session (not tool output); a match shows a snippet under the session. Picking a folder shows only its sessions, with **+ new task** and **open folder**.
- **Selected session** (right): one bar with its status, title and folder. On the right:
  - **terminal | log** switches between the live screen and the readable log (only for sessions running in the app).
  - **open here** / **open in cmd** when it isn't running.
  - **···** for everything you can do to the session: the same menu as right-clicking it in the list.
  - **claude setup** and **settings**, kept apart by a line because they're for everything, not this session. **claude setup** edits your own CLAUDE.md and the project's (instructions Claude reads in every session), adds custom agents (15 starters in four groups: code (reviewer, security-reviewer, test-writer, debugger, refactorer, optimizer, explainer), project (docs-writer, commit-writer, dependency-updater, researcher), data (sql-helper, data-analyst, log-analyst) and plc (plc-reviewer); yours or the project's), edits or removes them, and shows your skills, MCP servers (`claude mcp list`) and hooks.
  - **···** → **details** (or `i`) shows the details: full folder, branch, prompt count, dates, PID, session ID, **tokens** used (in / out) and how full its **context** is now, the resume command with a copy button, and the first prompt. It stays open or closed until you toggle it again; **hide** closes it.
- **Log**: the session's recent conversation (your prompts, Claude's replies, tool calls and errors). For an open session it follows along live. Scroll up to pause; **↓ latest** jumps back to the end. Line wrapping is in **settings → log view**.
- **Keys:** `↑↓` or `j`/`k` select, `Enter` resume, `n` new task, `q` queue a prompt, `x` mark, `/` search, `Esc` clear.

## Start work and let it run

- **New task:** **+** above the list (or `n`). Pick a folder (it suggests the ones you've worked in), type what Claude should do, and **start here** or **start in a window**. Claude starts working on it right away.
  - Optional: model (fable, opus, sonnet, haiku), effort (low … max) and permissions (plan first, ask every time, accept edits, auto). The box remembers your last choice.
  - An empty prompt just opens a session in that folder. A half-typed prompt is kept if you close the box.
  - **+ folder** adds more folders: the same prompt starts one Claude in each (up to 8).
  - **start in background** runs it without a window (`claude --bg`). It shows up in the list as "background"; **open here** (or Enter) shows it in a terminal here (`claude attach`), and closing that terminal leaves it running. **end session** stops it; right-click → **remove background agent** deletes it.
  - **more…**: **every day / weekdays at HH:MM** saves it as a schedule instead of starting it (the dashboard has to be running then; up to an hour late is fine, e.g. after the PC wakes up; listed in **settings**). **Token cap**: the dashboard ends the task once it has used that many tokens (in the app and in the background). **Remote control**: continue the session from claude.ai or the Claude app on your phone.
  - `Ctrl+Enter` starts.
- **Saved prompts:** the chips under the prompt (review changes, write tests, fix the build, catch me up, commit). Click one to use it, **+ save** keeps what you typed (give it a name, Enter), hover a chip and click **×** twice to remove it.
- **Queue a prompt:** right-click a session running here → **queue a prompt…** (or `q`). It's typed in for you when Claude is ready: one prompt per turn, in order, never while a permission prompt or question is open, and not while you're typing in that terminal. Queued prompts show above the terminal with **×** to drop them. Works for sessions in the built-in terminal (the app can't type into other windows).
- **Notifications:** when a session finishes (Claude wrote something; a recap or a compaction while it's idle doesn't count) or needs your answer while you're looking at something else, you get a Windows notification (click it to go there), the window title shows a count like `(2) Claude Sessions`, and the session's status word turns bold until you look at it. This needs the dashboard window open; Edge asks once to allow notifications. Turn it off in **settings**.
- **Parallel attempts** (git repos): in the new-task box, pick **2–4 attempts side by side**. Each Claude gets its own copy of the repo (a git worktree in `<repo>\.claude\worktrees\`, branch `attempt/…`) and works on the same prompt.
  - They start from your last commit; uncommitted changes aren't in them (the box tells you).
  - They show up together at the top of the list under **attempts · <prompt>**, each row saying what that attempt is doing. Compare them with the **changes** tab.
  - **keep attempt N** (click twice) ends all of them and brings attempt N's changes into your folder as **staged, uncommitted** changes, so the commit is still yours. Then the copies and branches are removed.
  - It changes nothing if attempt N conflicts with commits made since, or with uncommitted changes of yours in the same files; it tells you what to do instead.
  - **discard all** (click twice, on the group) ends them and removes the copies and branches. Your folder isn't touched.
  - The worktrees folder is added to the repo's local `.git/info/exclude` (never committed), so `git status` stays clean.
- **When it's done, start…** (right-click a session): a new task that starts by itself when that session is ready (or ended), e.g. "review what it changed". **add its last reply to the prompt** passes the result along. It shows above the session with **×** to cancel it. Works for sessions in windows too.
- **Fork** (right-click → **fork: try another way**): a copy of the conversation that goes its own way; the original stays as it was.
- **Activity:** the **activity** tab shows what a session's Claude and its helpers are doing, live, for **this turn**, the **last hour** or the **whole session**:
  - A **flow map**: what was read, searched or fetched (left) flows into Claude and its subagents and workflow agents (middle), and out to edited files (right); commands and MCP servers go both ways (⇄). Lines are thicker for more calls and move while a call runs. Click a file, command or agent to light up its calls below.
  - A **timeline**: one lane for Claude, one per helper, one for background commands (from start until they finished, failed or were stopped). Parallel calls stack; idle stretches are folded into a small gap so busy parts stay readable. Thin grey lines are Claude thinking. Click a call for its details (command, file, time, error).
  - It reads Claude's own transcripts, so it shows Claude's tool calls; what a shell command does to files itself isn't visible.
- **Changes:** the **changes** tab (next to terminal | log) lists every file the session changed, with a diff against how the file was before the session first touched it. This uses the copies Claude keeps itself, so it works with or without git and for finished sessions too.
  - Files in the session's folder come first; Claude's notes and scratch files are under **outside this folder**.
  - Edits made by shell commands (scripts, `git checkout`, …) aren't tracked.
  - **review…** opens the new-task box with a ready prompt (the file list and the diff) for another Claude to review the changes, set to **plan first** so it only reads. Also in the right-click menu: **show its changes**, **review its changes…**.

## Projects

A project is a named group of chats, from any folders, that know about each other.

- **Make one:** folder picker → **+ new project…**. Give it a name and, if you like, instructions every chat in it gets (what the project is, how its chats work together).
- **Add chats:** drag a chat onto a project (its row or one of its chats), or right-click a chat → **project…** and pick one (or make a new one there). Mark several first (Ctrl+click) to move them together. A chat is in one project at most; **leave project** takes it out.
- **Work in it:** pick the project in the folder picker. The list shows its chats, and **+ new task** (or `n`, or a "+" strip) starts new chats in it. A fork of a project chat joins the same project, and so does the session `/clear` starts.
- **What each chat knows:** on its next prompt, Claude gets a short note: the other chats in the project (title, folder, running or closed), where to read each one's conversation, the project instructions, and the **message name** of each running chat. It gets the note again only when something in it changes, and after `/compact` or `/clear`.
- **Talking between chats:** the chats work as a team without being told to. When something you ask about was made by another chat, Claude looks it up in that chat's conversation. When its answer changes another chat's work (a correction, a review finding, a decision), it sends that chat a message itself and tells you which chat it told. When it needs something only another chat knows, it asks that chat. Messages go with Claude Code's own `SendMessage`, and the other chat can answer the same way. A closed chat can't get messages; Claude reads its conversation instead.
- **Seeing the messages:** a message a chat received shows in its log as its own entry (⇄ from …), and a sent one as `SendMessage(to …: …)`. The conversation files have them too.
- **How it works:**
  - Each project chat's conversation is kept as readable text in `data\projects\<project>\`.
  - The note comes from a hook, `project_hook.py`, that the dashboard passes to the chats it starts (`claude --settings data\hooks.json`). Your own `settings.json` isn't changed.
  - Chats you start yourself in cmd, outside the dashboard, don't get the note. Neither do chats started before the dashboard was updated, until they're reopened (a dashboard restart does that).
  - `SendMessage` itself isn't limited to the project: Claude Code lets any local chat message any other.
  - Reading another chat's conversation is a file read outside the chat's own folder. In manual permission mode Claude asks you first.

## The dog

A small ASCII dog lives in a strip under the list. It walks, sits, naps and dreams (more at night), sniffs, digs,
scratches, stretches, rolls over, gives a paw, pounces on things in the grass, chases its tail until it's dizzy, chases
butterflies, sneezes, hiccups, yawns and now and then barks, or howls at the moon at night. It never leaves its strip,
lies still while you type, and stops when the window or the list is hidden.

- **Click** it to pet it (if it's sitting, it gives you a paw), **hold** for a belly rub, **drag** to carry it,
  **double-click** for a backflip, **right-click** and it plays dead.
- **Click the grass** for a treat. After five in ten minutes it's full and buries the next one, then digs it up and eats
  it some time later. **Double-click the grass** to throw a ball; it fetches it back and sometimes plays with it on its
  own afterwards. Swipe the mouse across the grass and it chases the pointer.
- It barks when a chat finishes, looks up with a "?" when one needs you, gets the zoomies for a new chat, digs when you
  delete one, and greets you when you come back after a while.
- **settings → a dog under the list** turns it off (kept per browser).

## Actions

- **Double-click** a session (or press `Enter`) to open it. It opens a new terminal in the right folder and runs `claude --resume <id>`.
- **Right-click** a session (or use **···**) for everything else: queue a prompt, end it, open here or in a window, new task in that folder, open the folder, details, rename, copy the resume command, pin, hide, delete.
- **Rename** a session with `F2` or right-click → **rename**. Type the name, then press Enter (Esc cancels). Names are stored by the dashboard (`data/state.json`), not in Claude's files, so Claude's own `/resume` list keeps its title. Clear the name, or use right-click → **back to claude's title**, to undo it.
- **End a session:** right-click → **end session**, then click again to confirm.
  - Built-in terminal: Claude exits as if you pressed Ctrl+C twice.
  - cmd / Windows Terminal window: the Claude process is stopped and the window stays open at its prompt.
  - It's a deliberate end, so the session doesn't show up under **closed**.
- **Delete a session:** right-click → **delete** and click again, or press `Delete` twice.
  - The conversation and Claude's folders for it (`<id>.jsonl`, its subfolder, `file-history`, `session-env`) go to the **Windows Recycle Bin**, so you can restore them from there.
  - Claude's `/resume` won't list it anymore.
  - Running sessions have to be ended first. With several sessions marked, it deletes all marked ones.
- **Ctrl+click** several sessions (or press `x`) to mark them, then use **resume N** under the list.
- **show N empty** / **N hidden** under the list bring back empty or automated sessions and hidden ones.

## Built-in terminal

Sessions can run inside the dashboard: **open here** (or **start here** in the new-task box) starts Claude in a terminal in the right-hand pane. Type into it exactly as in cmd.

- **Ctrl+C** copies when text is selected, and otherwise goes to Claude. **Ctrl+V** pastes. **Shift+Enter** adds a new line in your prompt.
- **Split screen:** thin **+** strips sit on the right edge of the terminal area and at the bottom of each column. Click one for **new chat** (a new Claude right there, in the main session's folder), **new task…**, or one of your open and recent sessions; the right strip adds a column, a bottom strip adds a pane under that column. You can also drag a session from the list onto a strip, or right-click it → **open beside**. Up to 6 panes, 3 columns. Each side pane is that session's live terminal; type in it directly. Click a side pane's header to swap it into the main pane (which has the log, changes, details and menu), and **×** to close it (the session keeps running). Picking a session that's in a side pane, in the list, jumps to its pane; `j`/`k` skip it. The layout is remembered; narrow windows show the main pane only.
- **Screenshots and files:** paste a screenshot with Ctrl+V, or drop files on the terminal. They're saved in `data\uploads` (kept 14 days) and their path is typed into the prompt, so Claude can look at them.
- Closing the dashboard window doesn't stop the session. Reopen the window, or press F5, and the screen comes back.
- **···** → **end session** ends Claude. It asks for a second click first.
- The terminal tab and the log tab switch between the live screen and the readable conversation log.
- In-app sessions run inside the dashboard server. If the server stops (a restart or crash), they end and appear under **closed**, ready to reopen.
- A session already open in a cmd window can't be moved in. Close it there, then **open here**.
- Set **settings → open sessions in → this app** to make Enter, **reopen all** and **resume N** open sessions here.
- Needs `pip install pywinpty websockets`. The terminal component (xterm.js) loads from cdn.jsdelivr.net, so the first load needs internet.

## Settings (top right)

Everything saves as you change it. Hover a setting for what it does.

- **Open sessions in:** this app (built-in terminal), a new cmd window, or Windows Terminal (new tab or new window).
- **Claude arguments:** added to every launch, e.g. `--permission-mode auto`.
- **Window size** of the dashboard when it opens:
  - **edge decides:** usually the size you last left it at.
  - **maximized**
  - **fixed size:** width × height in screen pixels. **use this window** fills them in from the window as it is now; size or maximize it first.
- **Notify me when claude is done or needs me** (see above). Kept per browser.
- **Wrap long lines in the log** (off: scroll sideways). Kept per browser.
- **Start with Windows:** runs the dashboard in the background after you sign in, so it can see what was open before a restart. Turn this on.
- **Start menu & taskbar shortcut:** adds "Claude Sessions" to the Start menu; needed for the taskbar pin.
- **Usage:** tokens today and over the last 7 days, all sessions together (in = input + cache writes, out = output; hover for each day).
- **Scheduled:** your scheduled tasks, with **×** to remove one.
- **restart server** (bottom): see *How it works*.

## How it works

- `server.py` is a small Python server (standard library only) on `127.0.0.1:7865`. It reads `~/.claude/projects/*/*.jsonl` and `~/.claude/sessions/*.json`. It changes things there only when you ask: deleting a session (to the Recycle Bin), or saving a CLAUDE.md or an agent in **claude setup** (top right) (removed agents go to the Recycle Bin).
- Transcripts are indexed incrementally. The first scan takes about 2 s; after that only new lines are read.
- Its own files are in `data/`: `index-cache.json` (safe to delete), `state.json` (pins, hidden, settings, open-session history) and `server.log`.
- It only accepts requests from its own page. Other websites can't trigger launches.
- To stop it, end the `pythonw.exe` process running `server.py` in Task Manager.
- **Restart** (to load dashboard updates): **settings → restart server**, or double-click `restart.py`.
  - Sessions open in the app are ended gently and then resumed in the app automatically. Anything Claude was in the middle of is interrupted; type "continue" there.
  - `restart.py --when-idle` waits until no in-app session is working first.
  - What happened is written to `data/restart.log`.
  - An open dashboard window reloads itself when the server or page has changed. It waits while a dialog is open or a text field has focus.
