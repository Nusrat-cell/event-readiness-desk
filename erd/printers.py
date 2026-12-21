"""Check the printers planned for an event."""

MIN_FIRMWARE = (3, 2)


def parse_fw(text):
    return tuple(int(p) for p in text.split("."))


def check_printers(printers, template_width_mm, expected_attendees, per_printer_per_hour=240, door_hours=3):
    findings = []
    working = [p for p in printers if p.get("status") != "repair"]
    if not working:
        return [{"level": "block", "msg": "no working printer assigned"}]
    for p in printers:
        pid = p["id"]
        if p.get("status") == "repair":
            findings.append({"level": "fix", "msg": f"{pid} is in repair, swap before shipping"})
            continue
        if p.get("roll_mm") != template_width_mm:
            findings.append({"level": "block",
                             "msg": f"{pid} has {p.get('roll_mm')} mm rolls but the badge is {template_width_mm} mm wide"})
        if parse_fw(p["firmware"]) < MIN_FIRMWARE:
            findings.append({"level": "fix", "msg": f"{pid} firmware {p['firmware']} is old, update to 3.2 or later"})
        if not p.get("test_print_ok"):
            findings.append({"level": "fix", "msg": f"{pid} has no passed test print on file"})
    capacity = len(working) * per_printer_per_hour * door_hours
    peak = int(expected_attendees * 0.6)  # most people arrive in the first part of doors
    if peak > capacity:
        need = -(-peak // (per_printer_per_hour * door_hours))
        findings.append({"level": "fix",
                         "msg": f"{len(working)} printers may queue at the peak ({peak} badges in {door_hours} h), plan for {need}"})
    if len(working) == len(printers) and len(printers) < 2:
        findings.append({"level": "fix", "msg": "only one printer and no spare, one jam stops the door"})
    return findings
