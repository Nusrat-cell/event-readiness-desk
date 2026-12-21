"""Customer records: who we spoke to, when, and what we promised to do next."""
from .util import d

STALE_AFTER_DAYS = 45


def follow_ups(records, today):
    """Promised next actions that are due or overdue, oldest first."""
    out = []
    for r in records:
        nxt = r.get("next_action")
        if not nxt:
            continue
        due = d(nxt["due"])
        if due <= today:
            out.append({"customer": r["customer"], "action": nxt["what"], "owner": nxt.get("owner", "nobody"),
                        "days_overdue": (today - due).days})
    return sorted(out, key=lambda x: -x["days_overdue"])


def gone_quiet(records, today):
    """Customers with no logged contact for a long time and no next action planned."""
    out = []
    for r in records:
        log = r.get("contacts", [])
        if not log:
            out.append({"customer": r["customer"], "days": None, "msg": "no contact logged at all"})
            continue
        last = max(d(c["date"]) for c in log)
        age = (today - last).days
        if age > STALE_AFTER_DAYS and not r.get("next_action"):
            out.append({"customer": r["customer"], "days": age, "msg": f"last contact {age} days ago and nothing planned"})
    return out


def who_to_call(records, customer):
    """Most recently used contact person for a customer, so support does not email the wrong person."""
    for r in records:
        if r["customer"] == customer and r.get("contacts"):
            latest = max(r["contacts"], key=lambda c: c["date"])
            return latest["person"]
    return None
