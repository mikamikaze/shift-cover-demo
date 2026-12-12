"""The whole chain from message to booking, with a simulated clock. Runs against saved Jev answers."""
import datetime as dt
import os

import pytest

from app import clock as clock_module
from app import data, flow

os.environ.setdefault("DEMO_OFFLINE", "1")  # offline by default; DEMO_OFFLINE=0 fills the cache once

T = lambda h, m, day=12: dt.datetime(2026, 12, day, h, m)  # noqa: E731
SHIFT = "2026-12-13_sodermalm_opening"
ERIK_TEXT = next(m["text"] for m in data.load_messages() if m["id"] == "M05")
M03_TEXT = next(m["text"] for m in data.load_messages() if m["id"] == "M03")


@pytest.fixture
def f():
    return flow.Flow(clock_module.Clock(T(8, 10)))


def open_case(f, at=T(8, 12)):
    f.receive_message("E06", ERIK_TEXT, at)
    return f.open_cases()[0]


def offers_to(case, status="sent"):
    return [o["employee_id"] for o in case["offers"] if o["status"] == status]


def test_erik_to_mona(f):
    case = open_case(f)
    assert case["status"] == "WAITING_FOR_MANAGER"
    assert case["shift_id"] == SHIFT
    assert f.schedule["shifts"][SHIFT]["employee_id"] is None
    assert [c["employee_id"] for c in case["candidates"]][0] == "E07"
    f.advance_to(T(8, 41))
    assert case["status"] == "WAITING_FOR_MANAGER"
    f.advance_to(T(8, 42))
    assert case["status"] == "QUESTIONS_SENT"
    assert len(offers_to(case)) == 3
    assert "E07" in offers_to(case) and "E01" not in offers_to(case)
    assert case["first_question_at"] == T(8, 42)
    assert f.minutes_to_first_question(case) == 30
    f.receive_message("E07", "Yes, I'll take it", T(8, 47))
    assert case["status"] == "BOOKED"
    assert f.schedule["shifts"][SHIFT]["employee_id"] == "E07"
    assert any(e["tag"] == "BOOKING" and "E07" in e["text"] or "Mona" in e["text"] for e in f.log if e["tag"] == "BOOKING")


def test_manager_approves_at_once(f):
    case = open_case(f)
    f.advance_to(T(8, 15))
    f.manager_approves(case)
    assert case["status"] == "QUESTIONS_SENT"
    assert case["first_question_at"] == T(8, 15)
    assert f.minutes_to_first_question(case) == 3


def test_manager_changes_order(f):
    case = open_case(f)
    f.advance_to(T(8, 20))
    f.manager_changes(case, ["E09", "E04", "E14", "E07"])
    assert case["status"] == "QUESTIONS_SENT"
    assert offers_to(case) == ["E09", "E04", "E14"]


def test_tilde_yes_is_blocked(f):
    case = open_case(f)
    f.advance_to(T(8, 42))
    f.receive_message("E08", "I can do it", T(8, 45))
    assert case["status"] == "QUESTIONS_SENT"
    assert f.schedule["shifts"][SHIFT]["employee_id"] is None
    blocked = [e for e in f.log if e["tag"] == "RULES" and e.get("rules") == ["R5", "R6"] and "Tilde" in e["text"]]
    assert blocked, [e["text"] for e in f.log]
    assert any(m["to"] == "E08" and m["from"] == "system" for m in f.chat)


def test_two_yes(f):
    case = open_case(f)
    f.advance_to(T(8, 42))
    f.receive_message("E07", "Yes, I'll take it", T(8, 47))
    f.receive_message("E04", "Yes, I'll take it", T(8, 47))
    assert case["status"] == "BOOKED"
    assert f.schedule["shifts"][SHIFT]["employee_id"] == "E07"
    to_amir = [m["text"] for m in f.chat if m["to"] == "E04" and m["from"] == "system"]
    assert any("already been filled" in t for t in to_amir), to_amir


def test_quiet_hours(f):
    f.clock.set(T(22, 25))
    case = open_case(f, T(22, 30))
    f.advance_to(T(23, 0))
    assert case["status"] == "WAITING_FOR_MANAGER"
    assert offers_to(case) == []
    f.advance_to(T(6, 59, day=13))
    assert offers_to(case) == []
    f.advance_to(T(7, 0, day=13))
    assert case["status"] == "QUESTIONS_SENT"
    assert case["first_question_at"] == T(7, 0, day=13)


def test_everyone_declines(f):
    case = open_case(f)
    f.advance_to(T(8, 42))
    first_round = offers_to(case)
    for who in first_round:
        f.receive_message(who, "Sorry, can't this time", T(8, 50))
    assert case["status"] == "QUESTIONS_SENT"
    second_round = offers_to(case)
    assert second_round and not set(second_round) & set(first_round)
    assert "E01" not in second_round
    for who in second_round:
        f.receive_message(who, "Sorry, can't this time", T(8, 55))
    assert case["status"] == "ESCALATED"
    assert any(m["to"] == "E01" and m["from"] == "system" and "attention" in m["text"] for m in f.chat)


def test_not_an_absence(f):
    f.receive_message("E09", M03_TEXT, T(7, 45, day=11))
    assert f.open_cases() == []
    assert f.cases == []
    assert any(e["tag"] == "JEV" for e in f.log)


def test_unclear_reply(f):
    case = open_case(f)
    f.advance_to(T(8, 42))
    f.receive_message("E07", "Maybe, I'll get back to you", T(8, 48))
    assert case["status"] == "QUESTIONS_SENT"
    assert f.schedule["shifts"][SHIFT]["employee_id"] is None
    assert any(m["to"] == "E07" and m["text"] == "Please reply yes or no." for m in f.chat)
    assert "E07" in offers_to(case)


def test_case_holds_no_reason_for_the_absence(f):
    case = open_case(f)
    for word in ("fever", "throat", "sick"):
        assert word not in str(case).lower()
        assert all(word not in e["text"].lower() for e in f.log)


def test_every_log_row_has_time_tag_and_case(f):
    open_case(f)
    for entry in f.log:
        assert isinstance(entry["time"], dt.datetime)
        assert entry["tag"] in ("JEV", "RULES", "FLOW", "BOOKING")
        assert "case_id" in entry
