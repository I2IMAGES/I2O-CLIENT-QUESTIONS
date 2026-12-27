# Work status dashboard: project record and SOP

Last updated: Dec 27, 2026. Covers the work done Dec 15–26, 2026. The Questions for EJ page has its own record: [SOP-questions-page.md](SOP-questions-page.md).

This repo is public. This file names no clients and holds no private work data, secrets or webhook addresses. Where a value is private, the file says where it is kept instead.

---

## 1. Executive summary

**Goal:** one page that EJ opens in the morning to see what needs him, across Claude Code, Claude Projects and Duet, without opening each project.

**What exists now:**
- A private Claude artifact, **Work status** (https://claude.ai/artifact/3k3WA69sweTGAHyHuegiSg). Only EJ can open it.
- It shows four things:
  - **Meetings** today and tomorrow, each matched to the client's Claude Project (ALL CAPS name) and Duet project (hyphenated name).
  - **Claude Code sessions** sorted into Waiting on you, Ready for your review, In progress, and Finished this week.
  - **Open tasks from all 45 Duet projects**, sorted into Your move, Claude says done: sign off, and Claude working. Overdue due dates show in red.
  - A one-line takeaway and count tiles at the top.
- A scheduled task refreshes it every day at **5:03 AM Arizona time** and ends with a short summary for EJ.

**Delivered:**
| Date | Change |
|---|---|
| Dec 15, 2026 | Dashboard built with sessions and meetings. Morning refresh scheduled. |
| Dec 16, 2026 | All Duet projects' Tasks pages added (PR i2images/i2o-client-questions#7). The duplicate, broken refresh task was deleted. |
| Dec 17, 2026 | Documented that only Google Calendar is read. |
| Dec 22, 2026 | The artifact tools changed. The refresh moved to the new tools the same day without losing data. |
| Dec 26, 2026 | Refresh steps and README updated to the new tools. `split_tasks.py` added. A read-only Calendly cross-check added (PR i2images/i2o-client-questions#8). |

## 2. Problem statement

EJ works in three places that did not talk to each other:
- **Claude Code sessions**, including this repo.
- **Claude Projects**, named in ALL CAPS.
- **Duet projects**, named with hyphens, one per client or topic, each with its own Tasks page.

EJ's own words on Dec 15: "I feel like I'm opening up a bunch of projects and I don't know where they are... there's stuff out here that I missed." The example was a review of a client's apps, due before a meeting, that had slipped. On Dec 16 he added: "What's the point in having all these different channels if none of you speak to one another?"

What was needed:
1. One place that lists what is waiting on EJ, wherever it lives.
2. A link from each upcoming meeting to that client's projects.
3. A daily refresh, with no work for EJ.

**Constraints that shaped the design:**
- Claude Project contents can't be read from here. Only their names can be matched.
- Duet chats aren't read. Each Duet project's **Tasks page** is read instead, and that read costs nothing. Messaging a Duet project would wake it and cost money, so the refresh never does.
- The repo is public, so data files are never committed.
- No automated email to clients, ever. The dashboard is read-only toward clients and Duet.

## 3. Technical implementation

### 3.1 How it flows

```
5:03 AM Arizona: scheduled task fires in the Claude Code session that built the dashboard
        |
        |-- list_sessions (mine) ---------------------> in/sessions.json
        |-- Google Calendar, read 3 times, merged ------> in/events.json
        |-- Calendly, same window (report only)
        |-- resolve_project_session per client ---------> in/projects.json
        |        python3 build.py in out NOW ------------> out/items.json, out/meetings.json
        |
        |-- db_get config/duet_task_urls (dashboard) ---> in/duet_task_urls.json
        |-- db_list each Duet Tasks page (read-only)
        |        split_tasks.py -------------------------> in/duet/<project>/tasks/<id>.json
        |        python3 build_duet.py in out NOW -------> out/duet.json
        |
        |-- upload_asset x3 to the dashboard ------------> /_blob/<id> addresses
        |-- db_write datasets/items|meetings|duet (ifVersion) -> point at the new files
        |-- delete_asset yesterday's 3 files (only after each update succeeded)
        v
EJ opens the dashboard. The page loads the three data sources and draws tiles and tables.
```

The working folder lives in the session's scratchpad. It is never committed.

### 3.2 Files in this repo
| File | What it does |
|---|---|
| `tools/work-dashboard/build.py` | Turns sessions, calendar events and project names into `items.json` and `meetings.json`. |
| `tools/work-dashboard/build_duet.py` | Turns saved Duet task rows into `duet.json`. |
| `tools/work-dashboard/split_tasks.py` | Splits one `db_list` output file into one JSON file per task, in the shape `build_duet.py` reads. |
| `tools/work-dashboard/README.md` | Short how-it-works notes, the tool used for each step, and known limits. |

### 3.3 Rules the scripts apply

**Sessions (`build.py`):**
- Archived sessions are left out.
- Each session is sorted by its status into one of four sections: Waiting on you, Ready for your review, In progress, Finished this week.
- A finished session drops off once it has been quiet for more than 7 days.
- Waiting and Review are listed oldest first, so the longest-waiting item is on top.
- The detail line is what the session says it needs, or else its last action.

**Meetings (`build.py`):**
- Duplicate events, cancelled events, all-day events and meetings that have already ended are left out.
- A project matches a meeting when they share a name word of 4 or more letters. Words like "coaching" and "session" are ignored.
- ALL CAPS names are listed as Claude Projects and hyphenated names as Duet projects. EJ keeps both on purpose.

**Duet tasks (`build_duet.py`):**
- A task is **open** when neither `done` nor `retired` is true.
- **Claude says done: sign off**: Claude proposed the task done (`doneProposed`, or its last history entry is `proposed_done`).
- **Your move**: the task is assigned to EJ, or it is flagged as needing him (`needsYou` or `aiboWaitSince` is set), or its last history entry is a question.
- **Claude working**: every other open task.
- Each group is sorted with overdue tasks first, then by days quiet, longest first. The description is cut at 220 characters.
- Projects whose Tasks page has no rows are listed in the data's notes.

### 3.4 Where the private pieces are kept
| Piece | Where |
|---|---|
| The list of Duet projects and their Tasks page addresses (45 as of Dec 26) | In the dashboard's own data, doc `config/duet_task_urls`, field `urls` |
| The three data sources | Dashboard docs `datasets/items`, `datasets/meetings`, `datasets/duet`. Each has `source.url` pointing at a `/_blob/<id>` file. |
| The page itself | The dashboard's own files (`index.html`). It is edited with the artifact tools, not from this repo. |
| The schedule | Scheduled task `trig_014BwhmRzdmmQ6zxqVGFKJvr`, cron `CRON_TZ=America/Phoenix 3 5 * * *`. It runs inside session `session_019YYfzyNqPwH4rpjLrjDQse`. |

### 3.5 Tools each step uses (from Dec 22, 2026)
| Step | Tool |
|---|---|
| Session list | `list_sessions` (mine, limit 100). The result is copied into `sessions.json` by hand, then checked: same number of sessions, same ids. |
| Calendar | Google Calendar `list_events`, America/Phoenix. Read twice for today and tomorrow (once sorted by start time, once unsorted), plus a today-only read. Merged by event id, copied into `events.json`, and checked against the event ids. |
| Calendly cross-check | Calendly `meetings-list_events` for the same window. Report only. |
| Client projects | `resolve_project_session` with the client's last name |
| Duet project list | `db_get`, path `config/duet_task_urls`, without `as_file`; the map is `data.urls` |
| Duet Tasks pages | `db_list`, slug = the id at the end of the Tasks page address, collection `tasks`, `as_file`, limit 1000 |
| Upload a data file | `upload_asset` |
| Point a data source at it | `db_write` op `update`, with `ifVersion` |
| Remove yesterday's file | `delete_asset`, after the update succeeded |

Before Dec 22 the same steps used `ArtifactData` and `Artifact`. Those tools no longer exist in this session.

## 4. Standard operating procedures

### 4.1 Setup for a new team member
1. Read this file, then `tools/work-dashboard/README.md`, then `START_HERE.md`.
2. You can't open the dashboard unless EJ shares it, and it holds private client work. Ask EJ before requesting access.
3. Don't change the schedule or create a second refresh task. There must be exactly one: `trig_014BwhmRzdmmQ6zxqVGFKJvr`.
4. Don't archive session `session_019YYfzyNqPwH4rpjLrjDQse`. The refresh runs inside it, and archiving it stops the refresh.
5. Python 3 is all the scripts need. They use only the standard library.

### 4.2 The daily run
The scheduled task does every step on its own. A person only reads the summary it ends with, which has:
- counts, and how many sessions and Duet tasks are waiting on EJ
- overdue Duet tasks
- today's and tomorrow's meetings
- any Calendly booking that Google is missing
- anything that failed

If a morning has no summary, follow 4.5 "Dashboard shows old data".

### 4.3 Testing a script change (before merging)
1. Use the last good run's input files as fixtures. They are in the session scratchpad, never in the repo.
2. Run the old and new script on the same inputs and the same `NOW`:
   - `python3 build.py <in> <out_old> <NOW>` (old version)
   - `python3 build.py <in> <out_new> <NOW>` (new version)
3. Compare the outputs. Every difference must be one you intended.
4. Check that no output row contains a secret or a webhook address.
5. Open a draft PR. Wait for the Cloudflare check to pass. It builds the Questions page, so this confirms the page wasn't broken.
6. After the merge, check the next morning's summary.

On Dec 26, 2026, running the current `build.py` and `build_duet.py` on the Dec 26 inputs reproduced that morning's three output files byte for byte.

### 4.4 Testing a change to the page or the refresh steps
1. Edit the page with the artifact tools (`edit_version` or `publish_version`), based on the live version.
2. Before publishing, check the script syntax (`node --check` on the extracted script).
3. Load the page with sample data in a headless browser. Confirm there are no console errors and that the row counts and tiles are right.
4. For a change to the refresh steps, update the scheduled task's prompt with `update_trigger`. Never delete it and create a new one.
5. Watch the next 5:03 AM run.

### 4.5 Troubleshooting
| Symptom | Likely cause | Fix |
|---|---|---|
| Dashboard shows old data, or the morning has no summary | The run didn't fire, fired late, or stopped partway | Check the task's last run with `get_trigger`. Run the steps by hand in the same session. On Dec 19 the trigger arrived but no run happened. On Dec 20 it arrived a day late. The cause wasn't found. |
| A tool named in the steps doesn't exist | The tools were renamed or replaced, as on Dec 22 | Find the replacement tools with ToolSearch. Map each step onto them. Stop before any write you can't map with certainty. Update the README and the task's prompt. |
| A data source points at a missing file | An old file was deleted before its update succeeded | Upload the file again and update the data source. The run order (upload, update, then delete) exists to stop this. |
| A Duet task looks finished but still shows | It is in *Claude says done: sign off* | EJ marks it done on that project's Tasks page. It drops off at the next refresh. |
| A Duet project is missing | It isn't in `config/duet_task_urls` | Add it (4.6). |
| A meeting is missing | It is on Apple Calendar only, or the event is on a calendar other than the primary one | Check Calendly in the summary. Apple Calendar can't be read from a cloud session. The client's Duet Tasks page often lists the call. |
| `resolve_project_session` returns an error naming a project id | The project exists, but this session can't message it | That's fine, because only the name is needed. Use the name from the other results. |
| A `data/users/me/...` read is refused | The tool wants the real user id | Use the id that the error names. |

### 4.6 Maintenance
- **Adding a Duet project:**
  1. Read `config/duet_task_urls` with `db_get`.
  2. Add `"<project name>": "<Tasks page address>"` to `urls`.
  3. Write it back with `db_write`, passing the version you just read.
  4. The next refresh reads the new project.
- **Removing a Duet project:** the same steps, deleting its entry.
- **Changing the refresh time:** use `update_trigger` with a new cron in `CRON_TZ=America/Phoenix`. Don't create a second task.
- **Keeping the README in step:** any change to the steps goes in `tools/work-dashboard/README.md` and in the task's prompt, in the same session.
- **Old files:** each run deletes yesterday's three files. After a successful run, the dashboard should hold exactly three uploaded files. Check with `list_assets`.

## 5. Reference

### 5.1 Data file shapes (sample values, not real)
`items.json`
```json
{"rows":[{"section":"1 Waiting on you","title":"Example session","detail":"Needs a yes on the draft","days_quiet":3,"last_activity":"Dec 23","link":"https://claude.ai/code/session_..."}],
 "meta":[{"label":"Built","value":"2026-12-26T12:03:59Z"}]}
```
`meetings.json`
```json
{"rows":[{"day":"Today","time":"12pm–1pm","meeting":"Client 1:1 Coaching","prep":"Claude Project: CLIENT NAME · Duet: client-name","link":"https://www.google.com/calendar/event?eid=..."}]}
```
`duet.json`
```json
{"rows":[{"group":"1 Your move","project":"client-name","task":"Build the session script","detail":"...","due":"Dec 24 (overdue)","days_quiet":2,"link":"https://claude.ai/artifact/...","key":"client-name/task-id"}]}
```

### 5.2 Data source update (what a run writes)
```json
{"source": {"...existing fields...": "...", "url": "/_blob/<new 32-character id>"},
 "updated": {"at": "<NOW>", "by": "Morning refresh"}}
```
Each update is sent with `ifVersion` set to the version just read, so a change made in between is never overwritten.

### 5.3 Checklists
**Run checker (reading a morning summary):**
- [ ] All 45 Duet projects read, 0 failed
- [ ] Three data sources updated, three old files deleted
- [ ] Every one of today's meetings appears in all three calendar reads
- [ ] Anything new under Waiting on you or Your move is noted to EJ

**Developer (before calling a change done):**
- [ ] Old and new outputs compared on the same inputs
- [ ] No private data, client names, email addresses or webhook addresses in the commit
- [ ] Cloudflare check passed on the PR
- [ ] README and the task's prompt match
- [ ] Next morning's run checked

**EJ (weekly, about 5 minutes):**
- [ ] Sign off or reject the tasks under *Claude says done*
- [ ] Clear or answer the oldest items under Waiting on you
- [ ] Tell Claude about any new Duet project, so it can be added to the list

## 6. Success metrics (observed, Dec 15–26, 2026)

| | Before Dec 15 | Dec 26 |
|---|---|---|
| Places EJ had to open to know what was waiting | Each session and project separately | One page |
| Duet projects covered | 0 | 45 (all in the list); 32 had task rows, 13 had none |
| Morning refreshes completed | none | Dec 17–18 and Dec 21–26 completed with 0 failed reads. Dec 19 and 20 were missed (see 4.5). |
| Time per run | n/a | About 3.5–4.5 minutes |
| Cost of reading Duet | n/a | No per-project charge: Tasks pages are read, and no Duet session is woken |
| Data files committed to the public repo | n/a | 0 |
| Tool change on Dec 22 | n/a | Moved to the new tools the same morning. No data source left pointing at a missing file. |

Example of what it surfaced: in its first week the dashboard showed overdue sign-offs, some more than six weeks late. Several were marked done in Duet between Dec 21 and 26 and dropped off the next morning.

These numbers come from this session's run reports. Nothing here was measured by an outside tool.

## 7. Lessons learned
1. **Read, don't message.** Reading Tasks pages gave full Duet coverage at no per-project cost. Messaging each project would have woken 45 sessions every morning.
2. **Upload, update, then delete.** That order, with a version check on each update, kept the dashboard whole through a tool change.
3. **A schedule needs the tools of the session it runs in.** A first refresh task that started a fresh session had no session list, project lookup or calendar. It was replaced by one that runs inside the building session.
4. **Calendars disagree.** A call can live only on Apple Calendar or come from a Calendly booking. Say plainly which calendars were read, and don't flag a call as missing from the one that was read.
5. **Write the tool names down where the schedule reads them.** When the tools changed, the README and the task's prompt both needed updating, not just the run.

## 8. Next steps
**Immediate**
- Check the Dec 27 run. It is the first to follow the new steps without hand-holding.

**Short term**
- Find out why the Dec 19 and Dec 20 runs didn't happen on time.
- Add a "last refreshed" warning on the page when the data is more than 26 hours old.
- Read Apple Calendar through EJ's Mac when it is attached. Calendar reads there timed out on Dec 25 and need fixing first.

**Long term**
- Pick up new Duet projects automatically instead of editing the list by hand.
- Add an optional weekly digest of tasks under *Claude says done* that have waited more than 7 days.
