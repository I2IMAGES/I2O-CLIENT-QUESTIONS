"""Builds the two data files for EJ's "Work status dashboard" artifact.

Inputs (JSON files written by the morning run, never committed: they hold private work data):
  sessions.json  - the "data" array from claude-code-remote list_sessions (mine=true)
  events.json    - Google Calendar events for today and tomorrow (union of the reads, deduped here by id)
  projects.json  - Claude Project (ALL CAPS) and Duet (hyphenated) project names from resolve_project_session
Outputs: items.json and meetings.json, each {"rows": [...], "meta": [...]}.
Usage: python3 build.py <in_dir> <out_dir> <now_iso>
"""
import json, os, sys, re
from datetime import datetime, timezone, timedelta

PHX = timezone(timedelta(hours=-7))  # America/Phoenix, no daylight saving
SECTION = {
    "SESSION_STATUS_BUCKET_BLOCKED": "1 Waiting on you",
    "SESSION_STATUS_BUCKET_REVIEW_READY": "2 Ready for your review",
    "SESSION_STATUS_BUCKET_WORKING": "3 In progress",
    "SESSION_STATUS_BUCKET_COMPLETED": "4 Finished this week",
}

def load(p):
    with open(p) as f:
        return json.load(f)

def main(src, out, now_iso):
    now = datetime.fromisoformat(now_iso.replace("Z", "+00:00"))
    sessions = load(os.path.join(src, "sessions.json"))
    events = load(os.path.join(src, "events.json"))
    projects = load(os.path.join(src, "projects.json"))

    items = []
    for s in sessions:
        if s.get("session_status") == "SESSION_STATUS_ARCHIVED":
            continue
        sec = SECTION.get(s.get("status_bucket"))
        if not sec:
            continue
        upd = datetime.fromisoformat(s["updated_at"].replace("Z", "+00:00"))
        days = (now - upd).days
        if sec.startswith("4") and days > 7:
            continue
        pts = s.get("post_turn_summary") or {}
        detail = pts.get("needs_action") or pts.get("recent_action") or ""
        items.append({
            "section": sec,
            "title": s.get("title") or "Untitled session",
            "detail": detail,
            "days_quiet": days,
            "last_activity": upd.astimezone(PHX).strftime("%b %-d"),
            "link": "https://claude.ai/code/" + s["id"],
        })
    items.sort(key=lambda r: (r["section"], -r["days_quiet"] if r["section"].startswith(("1", "2")) else r["days_quiet"]))

    def norm(x):
        return re.sub(r"[^a-z]", " ", x.lower()).split()

    seen, meetings = set(), []
    for e in sorted(events, key=lambda e: e["start"].get("dateTime", e["start"].get("date", ""))):
        if e["id"] in seen or e.get("status") == "cancelled":
            continue
        seen.add(e["id"])
        st = e["start"].get("dateTime")
        if not st:
            continue
        sdt = datetime.fromisoformat(st).astimezone(PHX)
        edt = datetime.fromisoformat(e["end"]["dateTime"]).astimezone(PHX)
        if edt < now.astimezone(PHX):
            continue
        title = e.get("summary", "")
        words = [w for w in norm(title) if w not in ("coaching", "with", "and", "the", "session", "call")]
        names = set(w for w in words if len(w) >= 4)
        proj = [p for p in projects if set(w for w in norm(p) if len(w) >= 4) & names]
        related = [i["title"] for i in items if not i["section"].startswith("4") and set(norm(i["title"])) & set(w for w in words if len(w) > 3 and w not in ("review", "apps", "before"))]
        # EJ's naming: ALL CAPS = a Claude Project (claude.ai), hyphenated lowercase = a Duet project. Both are kept on purpose.
        cp = [p for p in proj if p == p.upper()]
        du = [p for p in proj if p != p.upper()]
        parts = []
        if cp: parts.append("Claude Project: " + ", ".join(cp))
        if du: parts.append("Duet: " + ", ".join(du))
        prep = " · ".join(parts)
        if related:
            prep = (prep + ". " if prep else "") + "Open Claude work: " + "; ".join(related)
        meetings.append({
            "day": "Today" if sdt.date() == now.astimezone(PHX).date() else sdt.strftime("%a %b %-d"),
            "time": sdt.strftime("%-I:%M %p").lower().replace(":00 ", " ").replace(" ", "") + "–" + edt.strftime("%-I:%M %p").lower().replace(":00 ", " ").replace(" ", ""),
            "meeting": title,
            "prep": prep or "No matching Duet project or open Claude work found",
            "link": e.get("htmlLink", ""),
        })

    meta = lambda extra: [{"label": "Built", "value": now_iso}, {"label": "Script", "value": "tools/work-dashboard/build.py in i2images/i2o-client-questions"}] + extra
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "items.json"), "w") as f:
        json.dump({"rows": items, "meta": meta([{"label": "Source", "value": "Claude Code sessions (list_sessions, mine), archived left out, finished ones only from the last 7 days"}])}, f, indent=1)
    with open(os.path.join(out, "meetings.json"), "w") as f:
        json.dump({"rows": meetings, "meta": meta([{"label": "Source", "value": "Google Calendar, today and tomorrow, read twice and merged by event id; meetings already over left out"}])}, f, indent=1)
    print(len(items), "items,", len(meetings), "meetings")

if __name__ == "__main__":
    main(*sys.argv[1:4])
