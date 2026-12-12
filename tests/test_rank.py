"""Candidate ranking against the saved Jev answers. Never uses the network."""
import os

import pytest

from app import config, data, rank, rules

os.environ.setdefault("DEMO_OFFLINE", "1")  # offline by default; DEMO_OFFLINE=0 fills the cache once

SHIFT = "2026-12-13_sodermalm_opening"


@pytest.fixture
def schedule():
    s = data.load_schedule()
    rules.set_vacant(s, SHIFT)
    return s


def test_mona_first_and_karin_last_for_m05(schedule):
    ranked = rank.rank(schedule, SHIFT, rules.candidates(schedule, SHIFT))
    ids = [r["employee_id"] for r in ranked]
    assert ids[0] == "E07"
    assert ids[-1] == "E01"
    assert set(ids) == {"E01", "E04", "E07", "E09", "E14"}
    assert [r["rank"] for r in ranked] == [1, 2, 3, 4, 5]


def test_each_row_carries_the_numbers_for_the_log(schedule):
    row = rank.rank(schedule, SHIFT, ["E07"])[0]
    assert 0 <= row["wants_more_hours"] <= 1
    assert 0 <= row["fit"] <= 2
    assert 0 <= row["score"] <= 1
    assert row["last_resort"] is False


def test_state_holds_shift_wish_travel_and_experience(schedule):
    state, questions = rank.build_request(schedule, SHIFT, "E07")
    assert "Sunday" in state["shift"] and "08:30" in state["shift"] and "Tre Koppar Söder" in state["shift"]
    assert "opening" in state["shift"]
    assert state["wish_note"] == data.load_wishes()["E07"]
    assert state["travel_minutes_to_cafe"] == 22
    assert state["earlier_shifts_at_cafe"] == 35
    assert set(questions) == {"wants_more_hours", "fit"}
    assert questions["wants_more_hours"]["type"] == "noul"
    assert questions["fit"]["type"] == "score" and len(questions["fit"]["criteria"]) == 3


def test_score_is_computed_in_code_from_the_weights(schedule, monkeypatch):
    monkeypatch.setattr(rank, "assess", lambda schedule, shift_id, employee_id: {"wants_more_hours": 0.5, "fit": 2.0})
    assert rank.rank(schedule, SHIFT, ["E07"])[0]["score"] == pytest.approx(0.6 * 0.5 + 0.4 * 2.0 / 2)
    monkeypatch.setattr(config, "WEIGHT_WANTS_MORE_HOURS", 1.0)
    monkeypatch.setattr(config, "WEIGHT_FIT", 0.0)
    assert rank.rank(schedule, SHIFT, ["E07"])[0]["score"] == pytest.approx(0.5)


def test_changing_weights_does_not_change_the_questions(schedule, monkeypatch):
    _, before = rank.build_request(schedule, SHIFT, "E07")
    monkeypatch.setattr(config, "WEIGHT_WANTS_MORE_HOURS", 0.1)
    monkeypatch.setattr(config, "WEIGHT_FIT", 0.9)
    _, after = rank.build_request(schedule, SHIFT, "E07")
    assert before == after


def test_store_manager_is_last_whatever_the_score(schedule, monkeypatch):
    scores = {"E01": {"wants_more_hours": 1.0, "fit": 2.0}, "E07": {"wants_more_hours": 0.1, "fit": 0.0}}
    monkeypatch.setattr(rank, "assess", lambda schedule, shift_id, employee_id: scores[employee_id])
    ranked = rank.rank(schedule, SHIFT, ["E01", "E07"])
    assert [r["employee_id"] for r in ranked] == ["E07", "E01"]
    assert ranked[1]["last_resort"] is True


def test_equal_scores_fewest_planned_hours_that_week_first(schedule, monkeypatch):
    monkeypatch.setattr(rank, "assess", lambda schedule, shift_id, employee_id: {"wants_more_hours": 0.5, "fit": 1.0})
    hours = {e: rank.planned_hours_in_week(schedule, e, SHIFT) for e in ["E04", "E07", "E09", "E14"]}
    ranked = rank.rank(schedule, SHIFT, ["E04", "E07", "E09", "E14"])
    assert [hours[r["employee_id"]] for r in ranked] == sorted(hours.values())
