"""Message interpretation against the saved Jev answers. Never uses the network."""
import os

import pytest

from app import data, interpret

os.environ.setdefault("DEMO_OFFLINE", "1")  # offline by default; DEMO_OFFLINE=0 fills the cache once

MESSAGES = {m["id"]: m for m in data.load_messages()}


@pytest.fixture
def schedule():
    return data.load_schedule()


def test_m05_is_an_urgent_absence_for_sundays_opening_at_soder(schedule):
    result = interpret.interpret(MESSAGES["M05"], schedule)
    assert result["type"] == "absence_urgent"
    assert result["shift_id"] == "2026-12-13_sodermalm_opening"
    assert result["is_absence"] >= 0.5


def test_m03_is_not_an_absence(schedule):
    result = interpret.interpret(MESSAGES["M03"], schedule)
    assert result["is_absence"] < 0.5
    assert result["type"] not in ("absence_urgent", "absence_planned")


def test_one_call_with_four_questions_and_fallbacks(schedule):
    state, questions = interpret.build_request(MESSAGES["M05"], schedule)
    assert set(questions) == {"is_absence", "type", "urgency", "which_shift"}
    assert questions["is_absence"]["type"] == "noul"
    assert questions["type"]["type"] == "choice" and "other" in questions["type"]["criteria"]
    assert questions["urgency"]["type"] == "score" and questions["urgency"]["criteria"] == ["none", "within_a_week", "within_days", "today"]
    assert questions["which_shift"]["type"] == "choice" and "no_shift" in questions["which_shift"]["criteria"]
    assert "2026-12-13_sodermalm_opening" in questions["which_shift"]["criteria"]


def test_state_holds_the_message_its_time_and_the_senders_coming_shifts(schedule):
    state, _ = interpret.build_request(MESSAGES["M05"], schedule)
    assert state["message"] == MESSAGES["M05"]["text"]
    assert state["sent_at"] == "Saturday 2026-12-12, morning"
    assert "08:12" not in str(state)  # the minute is left out so a saved answer fits whenever a line is typed
    assert any("Sunday" in s and "Tre Koppar Söder" in s for s in state["sender_upcoming_shifts"])
    assert "answer" not in str(state).lower()


def test_result_carries_the_probabilities_for_the_log(schedule):
    result = interpret.interpret(MESSAGES["M05"], schedule)
    assert 0 <= result["type_probability"] <= 1
    assert result["urgency"] in ("none", "within_a_week", "within_days", "today")
