"""Builds duet.json for EJ's "Work status dashboard": the open tasks on every Duet project's Tasks page.

Inputs (written by the morning run, never committed: they hold private work data):
  <in_dir>/duet_task_urls.json   - {"<duet project name>": "<Tasks artifact url>", ...}
  <in_dir>/duet/<project>/tasks/<task id>.json - each task row's data object, as split_tasks.py writes them from a db_list as_file output
Output: <out_dir>/duet.json, {"rows": [...], "meta": [...]}.
Usage: python3 build_duet.py <in_dir> <out_dir> <now_iso>

A task is open when neither `done` nor `retired` is true. Groups:
  "1 Your move"                 - Claude asked EJ something, or the task is assigned to EJ
  "2 Claude says done: sign off" - Claude proposed it done; EJ hasn't confirmed
  "3 Claude working"            - everything else
"""
import glob, json, os, sys
from datetime import datetime, timezone, timedelta

PHX = timezone(timedelta(hours=-7))  # America/Phoenix, no daylight saving


def ts(x):
    try:
        return datetime.fromisoformat(str(x).replace("Z", "+00:00"))
    except ValueError:
        return None


def main(src, out, now_iso):
    now = ts(now_iso)
    today = now.astimezone(PHX).date()
    with open(os.path.join(src, "duet_task_urls.json")) as f:
        urls = json.load(f)
    rows, projects_seen = [], set()
    for path in sorted(glob.glob(os.path.join(src, "duet", "*", "tasks", "*.json"))):
        project = path.split(os.sep)[-3]
        task_id = os.path.basename(path)[:-5]
        with open(path) as f:
            t = json.load(f)
        projects_seen.add(project)
        if t.get("done") is True or t.get("retired") is True:
            continue
        last = (t.get("history") or [{}])[-1].get("kind", "")
        proposed = bool(t.get("doneProposed")) or last == "proposed_done"
        asks_ej = t.get("assignee") == "user" or bool(t.get("needsYou")) or bool(t.get("aiboWaitSince")) or last == "question"
        group = "2 Claude says done: sign off" if proposed else "1 Your move" if asks_ej else "3 Claude working"
        due = (t.get("due") or "").strip()
        overdue = bool(due) and due < today.isoformat()
        upd = ts(t.get("updatedAt")) or now
        detail = (t.get("description") or "").strip()
        if len(detail) > 220:
            detail = detail[:217].rstrip() + "..."
        rows.append({
            "group": group,
            "project": project,
            "task": t.get("title") or "Untitled task",
            "detail": detail,
            "due": (datetime.fromisoformat(due).strftime("%b %-d") + (" (overdue)" if overdue else "")) if due else "",
            "days_quiet": max(0, (now - upd).days),
            "link": urls.get(project, ""),
            "key": project + "/" + task_id,
        })
    rows.sort(key=lambda r: (r["group"], not r["due"].endswith("(overdue)"), -r["days_quiet"], r["project"]))
    meta = [
        {"label": "Built", "value": now_iso},
        {"label": "Script", "value": "tools/work-dashboard/build_duet.py in i2images/i2o-client-questions"},
        {"label": "Source", "value": "The Tasks page of every Duet project (%d read); open = not done and not retired" % len(urls)},
    ]
    missing = sorted(set(urls) - projects_seen)
    meta.append({"label": "Projects with no task rows", "value": ", ".join(missing) or "none"})
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "duet.json"), "w") as f:
        json.dump({"rows": rows, "meta": meta}, f, indent=1)
    counts = {}
    for r in rows:
        counts[r["group"]] = counts.get(r["group"], 0) + 1
    print(len(rows), "open Duet tasks:", counts)


if __name__ == "__main__":
    main(*sys.argv[1:4])
