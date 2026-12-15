# Work status dashboard

EJ's morning view of what needs him: https://claude.ai/artifact/3k3WA69sweTGAHyHuegiSg (private to EJ).

## What it shows
- **Meetings coming up:** today and tomorrow from Google Calendar (read twice and merged, so none is dropped), each matched by the client's name to their Claude Project (ALL CAPS name) and Duet project (hyphenated name). EJ keeps both on purpose.
- **Waiting on you:** Claude Code sessions that stopped to ask EJ something, oldest first, with what they need.
- **Ready for your review**, **In progress**, **Finished this week**.

## How it stays current
A scheduled task, "Work status dashboard: morning refresh" (`trig_014BwhmRzdmmQ6zxqVGFKJvr`), runs every day at 5:03 AM Arizona time inside the Claude Code session that built it (session_019YYfzyNqPwH4rpjLrjDQse, "Question submission testing"). That session has the tools the job needs; a fresh session does not (tested Dec 15: no session list, project lookup or calendar). Keep that session; archiving it stops the refresh.
1. lists EJ's sessions, reads the calendar, and looks up each client's projects
2. runs `build.py` from this folder
3. uploads `items.json` and `meetings.json` to the dashboard, points its two data sources at them, and deletes the previous day's files

The data files are never committed here: this repo is public and they hold private work data.

## Known limits (Dec 15, 2026)
- **An older broken task exists.** `trig_01TcQ1HLmNJCk3r1Ffthci96` starts a fresh session that lacks the tools; it changes nothing but sends a phone notice. Delete it in claude.ai under Routines.
- **Duet and Claude Project contents aren't readable.** The dashboard lists which projects go with a meeting, but not what's inside them. Each Duet project's own "Tasks" page was empty when checked.
- **Cowork sessions may not appear.** The session list a scheduled task can read may leave them out.

## Troubleshooting
- **Dashboard shows "stale":** the morning task didn't run or failed. Open the task's link above and look at its last run.
- **A meeting is missing:** check the connector (above), then whether the event is on the primary calendar.
