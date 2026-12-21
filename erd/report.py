"""Weekly view for the customer success lead.  python -m erd.report data/portfolio.json 2026-12-21"""
import json
import sys
from .util import d
from .readiness import event_status, share_on_track
from .desk import quiet_escalations
from .crm import follow_ups, gone_quiet
from .renewals import renewal_actions, upsell_signals, feedback_due


def build(data, today):
    statuses = [event_status(e, today) for e in data["events"]]
    return {
        "events": statuses,
        "on_track": share_on_track(statuses),
        "quiet": quiet_escalations(data["tickets"], today),
        "renewals": renewal_actions(data["contracts"], today),
        "upsell": upsell_signals(data["accounts"]),
        "feedback": feedback_due(data["events"], today),
        "follow_ups": follow_ups(data["records"], today),
        "gone_quiet": gone_quiet(data["records"], today),
    }


def render(rep):
    lines = ["WEEK PLAN", ""]
    lines.append(f"Events on track: {rep['on_track'] * 100:.0f}% (team target 90%)")
    for s in sorted(rep["events"], key=lambda s: s["date"]):
        if s["colour"] == "done":
            continue
        lines.append(f"  [{s['colour'].upper():5}] {s['date']} {s['event']} ({s['customer']}), setup deadline {s['deadline']}")
        for t in s["todo"]:
            lines.append(f"           open: {t}")
        for f in s["findings"]:
            if f["level"] != "note":
                row = f" (row {f['row']})" if f.get("row") else ""
                lines.append(f"           {f['level']}: {f['msg']}{row}")
    lines += ["", "Escalations the customer has not heard about:"]
    lines += [f"  {q['id']} {q['customer']}: {q['days_quiet']} days quiet, owner {q['owner']}, {q['title']}" for q in rep["quiet"]] or ["  none"]
    lines += ["", "Renewal quotes:"]
    lines += [f"  {r['customer']}: {r['msg']}" for r in rep["renewals"]] or ["  none"]
    lines += ["", "Feedback meetings:"]
    lines += [f"  {f['customer']} ({f['event']}): {f['msg']}" for f in rep["feedback"]] or ["  none"]
    lines += ["", "Promised follow-ups that are due:"]
    lines += [f"  {f['customer']}: {f['action']} ({f['owner']}, {f['days_overdue']} days overdue)" for f in rep["follow_ups"]] or ["  none"]
    lines += ["", "Customers gone quiet:"]
    lines += [f"  {g['customer']}: {g['msg']}" for g in rep["gone_quiet"]] or ["  none"]
    lines += ["", "Reasons to call:"]
    lines += [f"  {u['customer']}: {u['msg']}" for u in rep["upsell"]] or ["  none"]
    return "\n".join(lines)


if __name__ == "__main__":
    path, today = sys.argv[1], d(sys.argv[2])
    print(render(build(json.load(open(path)), today)))
