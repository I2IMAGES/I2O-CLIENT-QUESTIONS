# Work status dashboard

EJ's morning view of what needs him: https://claude.ai/artifact/3k3WA69sweTGAHyHuegiSg (private to EJ).

## What it shows
- **Meetings coming up:** today and tomorrow from Google Calendar (read twice and merged, so none is dropped), each matched by the client's name to their Claude Project (ALL CAPS name) and Duet project (hyphenated name). EJ keeps both on purpose.
- **Waiting on you:** Claude Code sessions that stopped to ask EJ something, oldest first, with what they need.
- **Duet project tasks:** the open tasks (not done, not retired) on the Tasks page of every Duet project, in three groups: *Your move* (Claude asked EJ something, or the task is his), *Claude says done: sign off* (Claude proposed it finished; EJ hasn't confirmed), and *Claude working*. Overdue due dates show in red. The project name links to that project's Tasks page.
- **Ready for your review**, **In progress**, **Finished this week**.

## How it stays current
A scheduled task, "Work status dashboard: morning refresh" (`trig_014BwhmRzdmmQ6zxqVGFKJvr`), runs every day at 5:03 AM Arizona time inside the Claude Code session that built it (session_019YYfzyNqPwH4rpjLrjDQse, "Question submission testing"). That session has the tools the job needs; a fresh session does not (tested Dec 15: no session list, project lookup or calendar). Keep that session; archiving it stops the refresh.
1. lists EJ's sessions, reads the calendar, and looks up each client's projects
2. runs `build.py` from this folder
3. reads every Duet project's Tasks page (read-only) using the project-to-page list kept privately in the dashboard (`config/duet_task_urls`), then runs `build_duet.py`
4. uploads `items.json`, `meetings.json` and `duet.json` to the dashboard, points its three data sources at them, and deletes the previous day's files

The data files are never committed here: this repo is public and they hold private work data.

## Known limits (Dec 15, 2026)
- **Only one refresh task should exist.** An older copy that started a fresh session (and lacked the tools) was deleted on Dec 16, 2026. If two "Work status dashboard: morning refresh" tasks ever show up, keep `trig_014BwhmRzdmmQ6zxqVGFKJvr`.
- **Claude Project (ALL CAPS) contents aren't readable** from here; only their names are matched to meetings.
- **Duet chats aren't read, only Tasks pages.** If a Duet project asks EJ something in chat without making a task, it won't appear in the Duet section (it may still appear under Waiting on you, from the session list). Reading the Tasks pages costs nothing per project; messaging each Duet project would wake it and cost money, so the refresh never does that.
- **New Duet projects aren't picked up automatically.** Add the project's name and Tasks page address to `config/duet_task_urls` in the dashboard (45 projects as of Dec 16, 2026). "Encrypted disaster-recovery drive" can't be read from a cloud session and is left out.
- **Only Google Calendar is read.** Some calls live on a different calendar on purpose, and the refresh can't reach it. A call missing from the Meetings table may be there; the client's Duet Tasks page often lists it.
- **Cowork sessions may not appear.** The session list a scheduled task can read may leave them out.

## Troubleshooting
- **A Duet task looks finished but still shows:** it's in *Claude says done: sign off*. Mark it done on that project's Tasks page and it drops off at the next refresh.
- **Dashboard shows "stale":** the morning task didn't run or failed. Open the task's link above and look at its last run.
- **A meeting is missing:** check the connector (above), then whether the event is on the primary calendar.
