"""Support desk: match a complaint to a known fix and keep escalations from going quiet."""
from .util import d

UPDATE_EVERY_DAYS = 2


def triage(text, runbook):
    low = text.lower()
    best, score = None, 0
    for entry in runbook:
        hits = sum(1 for k in entry["keywords"] if k in low)
        if hits > score:
            best, score = entry, hits
    if best is None:
        return {"known": False, "steps": [],
                "collect": ["event and customer", "device id", "time it happened", "photo or screenshot"],
                "action": "escalate to a developer after collecting the list above"}
    return {"known": True, "title": best["title"], "steps": best["steps"],
            "collect": [], "action": "try the steps, then escalate if it repeats"}


def quiet_escalations(tickets, today):
    """Escalations where the customer has not heard from us recently. Nothing should be left behind."""
    out = []
    for t in tickets:
        if t["status"] == "closed":
            continue
        if t["status"] == "escalated":
            waited = (today - d(t["last_customer_update"])).days
            if waited > UPDATE_EVERY_DAYS:
                out.append({"id": t["id"], "customer": t["customer"], "days_quiet": waited,
                            "owner": t.get("owner") or "nobody", "title": t["title"]})
        elif not t.get("owner"):
            out.append({"id": t["id"], "customer": t["customer"], "days_quiet": 0, "owner": "nobody", "title": t["title"]})
    return sorted(out, key=lambda x: -x["days_quiet"])
