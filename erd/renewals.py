"""Renewals, expansion signals and the first feedback meeting."""
from .util import d

QUOTE_LEAD_DAYS = 30
FEEDBACK_WITHIN_DAYS = 7


def renewal_actions(contracts, today):
    out = []
    for c in contracts:
        end = d(c["end"])
        send_by = end.fromordinal(end.toordinal() - QUOTE_LEAD_DAYS)
        if c.get("quote_sent"):
            continue
        left = (end - today).days
        if left < 0:
            out.append({"customer": c["customer"], "state": "expired", "msg": "contract ended without a quote, call today"})
        elif today > send_by:
            out.append({"customer": c["customer"], "state": "late",
                        "msg": f"quote should have gone out on {send_by.isoformat()}, {left} days left"})
        elif (send_by - today).days <= 14:
            out.append({"customer": c["customer"], "state": "soon", "msg": f"send quote by {send_by.isoformat()}"})
    order = {"expired": 0, "late": 1, "soon": 2}
    return sorted(out, key=lambda x: order[x["state"]])


def upsell_signals(accounts):
    """Plain rules a person can check. A signal is a reason to call, not a sale."""
    out = []
    for a in accounts:
        if a["peak_queue_minutes"] >= 10 and a["printers"] < a["suggested_printers"]:
            out.append({"customer": a["customer"],
                        "msg": f"queue of {a['peak_queue_minutes']} min at the door with {a['printers']} printers, suggest {a['suggested_printers']}"})
        if a["events_this_year"] >= 1.5 * max(a["events_last_year"], 1):
            out.append({"customer": a["customer"],
                        "msg": f"{a['events_this_year']} events this year against {a['events_last_year']}, ask about a larger plan"})
        if a.get("asked_about_lead_retrieval") and not a.get("has_lead_retrieval"):
            out.append({"customer": a["customer"], "msg": "asked about lead retrieval, follow up"})
    return out


def feedback_due(events, today):
    """First event of each customer: a feedback meeting within 7 days."""
    out = []
    for e in events:
        if not e.get("first_event") or e.get("feedback_meeting_done"):
            continue
        age = (today - d(e["date"])).days
        if age < 0:
            continue
        left = FEEDBACK_WITHIN_DAYS - age
        out.append({"customer": e["customer"], "event": e["name"],
                    "msg": ("overdue by %d days" % -left) if left < 0 else f"book it, {left} days left"})
    return out
