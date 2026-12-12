"""Sick risk: one Jev noul per cafe and day, read from the roster's load and wish notes. A signal, never a rule."""
import os

os.environ.setdefault("DEMO_OFFLINE", "1")

from app import data, risk  # noqa: E402

SUNDAY = "2026-12-13"


def test_risk_request_holds_the_roster_load_and_notes():
    schedule = data.load_schedule()
    state, questions = risk.build_request(schedule, "sodermalm", SUNDAY)
    assert state["cafe"] == "Tre Koppar Söder"
    assert state["day"] == "Sunday 2026-12-13"
    assert ":" not in state["day"]
    assert len(state["roster"]) == 2
    erik = [p for p in state["roster"] if p["person"] == "Erik"][0]
    assert erik["shift"].startswith("08:30-") and "opening" in erik["shift"]
    assert isinstance(erik["hours_planned_this_week"], float)
    assert isinstance(erik["days_in_a_row"], int) and erik["days_in_a_row"] >= 1
    assert isinstance(erik["late_shift_before_early"], bool)
    assert erik["wish_note"] == data.load_wishes()["E06"]
    assert set(questions) == {"sick_risk"} and questions["sick_risk"]["type"] == "noul"
    assert not {"expected", "answer", "key"} & set(state)


def test_risk_is_a_probability():
    value = risk.sick_risk(data.load_schedule(), "sodermalm", SUNDAY)
    assert 0 <= value <= 1


def test_empty_roster_is_zero_without_jev():
    schedule = data.load_schedule()
    for shift in schedule["shifts"].values():
        if shift["cafe_id"] == "sodermalm" and shift["date"] == SUNDAY:
            shift["employee_id"] = None
    assert risk.sick_risk(schedule, "sodermalm", SUNDAY) == 0.0


def test_days_in_a_row_counts_back_from_the_day():
    schedule = data.load_schedule()
    worked = sorted(s["date"] for s in schedule["shifts"].values() if s["employee_id"] == "E06")
    assert SUNDAY in worked
    expected, day = 0, SUNDAY
    while day in worked:
        expected += 1
        day = risk.day_before(day)
    assert risk.days_in_a_row(schedule, "E06", SUNDAY) == expected
