"""Check an attendee list before it is sent to the badge printers."""
import re

# rough width of one character in mm at the font size we use, per template
TEMPLATES = {
    "A6": {"width_mm": 105, "name_pt": 28, "lines": 2},
    "A7": {"width_mm": 74, "name_pt": 22, "lines": 2},
    "label62": {"width_mm": 62, "name_pt": 18, "lines": 1},
}


def chars_per_line(template):
    t = TEMPLATES[template]
    mm_per_char = t["name_pt"] * 0.3528 * 0.52  # points to mm, average glyph width
    return int((t["width_mm"] - 10) / mm_per_char)


def check_attendees(attendees, template):
    """Return a list of findings. level is block, fix or note."""
    if template not in TEMPLATES:
        return [{"level": "block", "row": None, "msg": f"unknown template {template}"}]
    t = TEMPLATES[template]
    limit = chars_per_line(template) * t["lines"]
    findings, seen = [], {}
    for i, a in enumerate(attendees, start=1):
        name = (a.get("name") or "").strip()
        code = (a.get("code") or "").strip()
        if not name:
            findings.append({"level": "block", "row": i, "msg": "no name, badge would print blank"})
            continue
        if not code:
            findings.append({"level": "block", "row": i, "msg": f"{name}: no check-in code, scanner cannot read it"})
        elif code in seen:
            findings.append({"level": "block", "row": i,
                             "msg": f"{name}: code {code} already used by row {seen[code]}, one person would check in as the other"})
        else:
            seen[code] = i
        if len(name) > limit:
            findings.append({"level": "fix", "row": i,
                             "msg": f"{name}: {len(name)} characters, about {limit} fit on {template}; shorten or use the small font"})
        if re.search(r"[^\w\s'.,&()\-]", name):
            findings.append({"level": "fix", "row": i, "msg": f"{name}: unusual characters, test print before the event"})
        if name.isupper() and len(name) > 6:
            findings.append({"level": "note", "row": i, "msg": f"{name}: all capitals, ask if that is wanted"})
        if not (a.get("company") or "").strip():
            findings.append({"level": "note", "row": i, "msg": f"{name}: no company line"})
    return findings
