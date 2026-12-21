import json
from datetime import date
from erd.badges import check_attendees, chars_per_line
from erd.printers import check_printers
from erd.readiness import event_status, share_on_track
from erd.desk import triage, quiet_escalations
from erd.renewals import renewal_actions, feedback_due, upsell_signals
from erd.crm import follow_ups, gone_quiet, who_to_call
from erd.util import working_days_before
from erd.report import build, render

DATA = json.load(open("data/portfolio.json"))
RUNBOOK = json.load(open("data/runbook.json"))
TODAY = date(2026, 12, 21)


def ev(name):
    return next(e for e in DATA["events"] if e["name"] == name)


def test_working_days_skip_weekends():
    assert working_days_before(date(2027, 1, 15), 5) == date(2027, 1, 8)
    assert working_days_before(date(2026, 12, 21), 1) == date(2026, 12, 18)


def test_long_name_is_flagged_as_fix():
    f = check_attendees([{"name": "A" * 80, "code": "1", "company": "x"}], "label62")
    assert any(x["level"] == "fix" and "characters" in x["msg"] for x in f)


def test_short_name_fits():
    assert check_attendees([{"name": "Ali Khan", "code": "1", "company": "x"}], "label62") == []


def test_duplicate_code_blocks_and_names_the_other_row():
    f = check_attendees([{"name": "A B", "code": "7", "company": "x"}, {"name": "C D", "code": "7", "company": "x"}], "A6")
    assert any(x["level"] == "block" and "row 1" in x["msg"] for x in f)


def test_missing_code_and_name_block():
    f = check_attendees([{"name": "", "code": "1"}, {"name": "Eva Lund", "code": ""}], "A6")
    assert len([x for x in f if x["level"] == "block"]) == 2


def test_wider_template_fits_more():
    assert chars_per_line("A6") > chars_per_line("label62")


def test_wrong_roll_width_blocks():
    f = check_printers([{"id": "P1", "roll_mm": 62, "firmware": "3.3", "status": "ok", "test_print_ok": True}], 105, 100)
    assert any(x["level"] == "block" and "62 mm" in x["msg"] for x in f)


def test_single_printer_without_spare_and_queue_warning():
    p = [{"id": "P1", "roll_mm": 105, "firmware": "3.3", "status": "ok", "test_print_ok": True}]
    f = check_printers(p, 105, 2000)
    assert any("spare" in x["msg"] for x in f)
    assert any("queue" in x["msg"] for x in f)


def test_old_firmware_and_missing_test_print():
    f = check_printers([{"id": "P1", "roll_mm": 62, "firmware": "3.1", "status": "ok", "test_print_ok": False},
                        {"id": "P2", "roll_mm": 62, "firmware": "3.3", "status": "ok", "test_print_ok": True}], 62, 50)
    msgs = " ".join(x["msg"] for x in f)
    assert "firmware" in msgs and "test print" in msgs


def test_event_status_colours():
    assert event_status(ev("Green Futures Summit"), TODAY)["colour"] == "green"
    assert event_status(ev("Retail Tech Forum"), TODAY)["colour"] == "red"
    assert event_status(ev("Health Data Expo"), TODAY)["colour"] == "done"


def test_no_integration_event_does_not_ask_for_integration_test():
    s = event_status(ev("HR Leaders Day"), TODAY)
    assert "integration tested (ticketing, CRM)" not in s["todo"]
    assert "attendee list loaded" in s["todo"]


def test_share_on_track_ignores_finished_events():
    s = [event_status(e, TODAY) for e in DATA["events"]]
    assert 0 < share_on_track(s) < 1


def test_triage_known_and_unknown():
    k = triage("the badge printer says offline again", RUNBOOK)
    assert k["known"] and "network" in k["steps"][0]
    u = triage("the screen flickers purple", RUNBOOK)
    assert not u["known"] and "device id" in u["collect"]


def test_quiet_escalation_and_unowned_ticket():
    ids = [x["id"] for x in quiet_escalations(DATA["tickets"], TODAY)]
    assert ids[0] == "T-1041" and "T-1046" in ids and "T-1044" not in ids and "T-1030" not in ids


def test_renewal_quote_lead_time():
    r = {x["customer"]: x["state"] for x in renewal_actions(DATA["contracts"], TODAY)}
    assert r["Hallbar AB"] == "expired"
    assert r["Aurora Summits"] == "late"      # 15 Jan minus 30 days was 16 Dec
    assert r["Nordlys Events"] == "soon"      # 31 Jan minus 30 days is 1 Jan
    assert "Fjordline Meetings" not in r      # quote already sent
    assert "Kontor Partners" not in r         # far away


def test_feedback_meeting_overdue_for_first_event():
    f = feedback_due(DATA["events"], TODAY)
    assert len(f) == 1 and "overdue" in f[0]["msg"]


def test_upsell_signals_need_a_reason():
    s = upsell_signals(DATA["accounts"])
    assert any("queue" in x["msg"] for x in s)
    assert not any(x["customer"] == "Kontor Partners" for x in s)


def test_report_renders_without_long_dashes_and_lists_red_event():
    text = render(build(DATA, TODAY))
    assert "Retail Tech Forum" in text and "[RED" in text
    assert "\u2013" not in text and "\u2014" not in text


def test_follow_ups_sorted_by_how_late():
    f = follow_ups(DATA["records"], TODAY)
    assert [x["customer"] for x in f] == ["Kontor Partners", "Nordlys Events"]
    assert f[0]["days_overdue"] == 4


def test_future_follow_up_is_not_listed():
    assert all(x["customer"] != "Fjordline Meetings" for x in follow_ups(DATA["records"], TODAY))


def test_customer_gone_quiet_needs_no_plan():
    g = gone_quiet(DATA["records"], TODAY)
    assert [x["customer"] for x in g] == ["Aurora Summits"]


def test_who_to_call_uses_latest_contact():
    assert who_to_call(DATA["records"], "Nordlys Events") == "Maja Lindqvist"
    assert who_to_call(DATA["records"], "Nobody Inc") is None
