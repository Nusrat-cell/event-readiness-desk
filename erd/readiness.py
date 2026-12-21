"""Is each upcoming event set up and tested at least 5 days before doors open?"""
from .util import d, working_days_before
from .badges import check_attendees
from .printers import check_printers

STEPS = ["template_approved", "attendees_loaded", "printers_assigned", "checkin_flow_tested", "integration_tested"]
NICE = {
    "template_approved": "badge template approved by customer",
    "attendees_loaded": "attendee list loaded",
    "printers_assigned": "printers assigned",
    "checkin_flow_tested": "check-in flow tested end to end",
    "integration_tested": "integration tested (ticketing, CRM)",
}
DAYS_BEFORE = 5


def event_status(event, today):
    day = d(event["date"])
    deadline = working_days_before(day, DAYS_BEFORE)
    todo = [s for s in STEPS if not event.get("steps", {}).get(s)]
    if event.get("integration") == "none":
        todo = [s for s in todo if s != "integration_tested"]
    findings = []
    if event.get("attendees"):
        findings += [dict(f, source="badges") for f in check_attendees(event["attendees"], event["template"])]
    if event.get("printers") is not None:
        width = {"A6": 105, "A7": 74, "label62": 62}[event["template"]]
        # printers use rolls of the badge width in this simplified model
        findings += [dict(f, source="printers") for f in
                     check_printers(event["printers"], width, event.get("expected", len(event.get("attendees", []))))]
    blocks = [f for f in findings if f["level"] == "block"]
    days_left = (deadline - today).days
    if day < today:
        colour = "done"
    elif blocks or (todo and days_left < 0):
        colour = "red"
    elif todo and days_left <= 3:
        colour = "amber"
    elif findings and any(f["level"] == "fix" for f in findings) and days_left <= 3:
        colour = "amber"
    else:
        colour = "green"
    return {"event": event["name"], "customer": event["customer"], "date": event["date"],
            "deadline": deadline.isoformat(), "days_to_deadline": days_left,
            "colour": colour, "todo": [NICE[s] for s in todo], "findings": findings}


def share_on_track(statuses):
    """Share of upcoming events not red. The team target is 90 percent."""
    upcoming = [s for s in statuses if s["colour"] != "done"]
    if not upcoming:
        return 1.0
    return sum(1 for s in upcoming if s["colour"] != "red") / len(upcoming)
