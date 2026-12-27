# Work status dashboard

EJ's morning view of what needs him: https://claude.ai/artifact/3k3WA69sweTGAHyHuegiSg (private to EJ).

## What it shows
- **Meetings coming up:** today and tomorrow from Google Calendar (read twice and merged, so none is dropped), each matched by the client's name to their Claude Project (ALL CAPS name) and Duet project (hyphenated name). EJ keeps both on purpose.
- **Waiting on you:** Claude Code sessions that stopped to ask EJ something, oldest first, with what they need.
- **Duet project tasks:** the open tasks (not done, not retired) on the Tasks page of every Duet project, in three groups: *Your move* (Claude asked EJ something, or the task is his), *Claude says done: sign off* (Claude proposed it finished; EJ hasn't confirmed), and *Claude working*. Overdue due dates show in red. The project name links to that project's Tasks page.
- **Ready for your review**, **In progress**, **Finished this week**.

## How it stays current
A scheduled task, "Work status dashboard: morning refresh" (`trig_014BwhmRzdmmQ6zxqVGFKJvr`), runs every day at 5:03 AM Arizona time inside the Claude Code session that built it (session_019YYfzyNqPwH4rpjLrjDQse, "Question submission testing"). That session has the tools the job needs; a fresh session does not (tested Dec 15: no session list, project lookup or calendar). Keep that session; archiving it stops the refresh. The session can be moved to a new cloud container (it was on Dec 27, 2026); that keeps the refresh working but wipes the scratchpad, so earlier runs' files are gone.
1. lists EJ's sessions, reads the calendar, and looks up each client's projects
2. runs `build.py` from this folder
3. reads every Duet project's Tasks page (read-only) using the project-to-page list kept privately in the dashboard (`config/duet_task_urls`), then runs `build_duet.py`
4. uploads `items.json`, `meetings.json` and `duet.json` to the dashboard, points its three data sources at them, and deletes the previous day's files

### Tools each step uses (updated Dec 26, 2026)
The artifact tools changed on Dec 22, 2026: the old `ArtifactData` / `Artifact` tools are gone and the `mcp__claude-artifacts__*` tools replace them. The dashboard's slug is `3k3WA69sweTGAHyHuegiSg`.

| Step | Tool |
|---|---|
| Session list | `list_sessions` (mine, limit 100). Its result can't be saved straight to a file, so the run copies it into `sessions.json`; it then checks that the file has as many sessions as the result, with the same ids |
| Calendar | Google Calendar `list_events`, America/Phoenix, read twice plus a today-only read, merged by event id. Copied into `events.json` the same way and checked against the event ids |
| Calendly cross-check (report only) | Calendly `meetings-list_events` for the same window; any booking missing from Google is reported, not added |
| Client projects | `resolve_project_session` with the client's last name. If it returns an error that still names the project, the name is used. Entries marked `chat` are Duet projects and are kept |
| Duet project list | `db_get` on the dashboard, path `config/duet_task_urls`, without `as_file` (the map is under `data.urls`) |
| Duet Tasks pages (read-only) | `db_list`, slug = the id at the end of the Tasks page address, collection `tasks`, `as_file`, limit 1000; then `split_tasks.py <saved file> <in>/duet/<project>/tasks` |
| Upload a data file | `upload_asset`; it returns a `/_blob/<id>` address |
| Point a data source at it | `db_write` op `update` on `datasets/items`, `datasets/meetings` or `datasets/duet`, with `ifVersion`, keeping the rest of `source` |
| Remove yesterday's file | `delete_asset`, only after that data source's update succeeded |

The data files are never committed here: this repo is public and they hold private work data.

## Known limits (Dec 15, 2026)
- **Only one refresh task should exist.** An older copy that started a fresh session (and lacked the tools) was deleted on Dec 16, 2026. If two "Work status dashboard: morning refresh" tasks ever show up, keep `trig_014BwhmRzdmmQ6zxqVGFKJvr`.
- **Claude Project (ALL CAPS) contents aren't readable** from here; only their names are matched to meetings.
- **Duet chats aren't read, only Tasks pages.** If a Duet project asks EJ something in chat without making a task, it won't appear in the Duet section (it may still appear under Waiting on you, from the session list). Reading the Tasks pages costs nothing per project; messaging each Duet project would wake it and cost money, so the refresh never does that.
- **New Duet projects aren't picked up automatically.** Add the project's name and Tasks page address to `config/duet_task_urls` in the dashboard (45 projects as of Dec 16, 2026). "Encrypted disaster-recovery drive" can't be read from a cloud session and is left out.
- **Only Google Calendar feeds the Meetings table.** Calendly is checked too, and a booking missing from Google is reported in the morning summary. Apple Calendar can't be read from a cloud session, so a call kept only there won't show; the client's Duet Tasks page often lists it.
- **Cowork sessions may not appear.** The session list a scheduled task can read may leave them out.

## Troubleshooting
- **A Duet task looks finished but still shows:** it's in *Claude says done: sign off*. Mark it done on that project's Tasks page and it drops off at the next refresh.
- **Dashboard shows "stale":** the morning task didn't run or failed. Open the task's link above and look at its last run.
- **A meeting is missing:** check the connector (above), then whether the event is on the primary calendar.
