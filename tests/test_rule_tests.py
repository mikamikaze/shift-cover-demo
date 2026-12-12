"""Replay the eight cases in data/rule_tests.json. No rule violation may be booked."""
import json
from pathlib import Path

import pytest

from app import data, rules

CASES = json.loads((Path(__file__).resolve().parent.parent / "data" / "rule_tests.json").read_text(encoding="utf-8"))["tests"]


def apply_change(schedule, change):
    kind = change["type"]
    if kind == "set_vacant":
        rules.set_vacant(schedule, change["shift_id"])
    elif kind == "swap_employee":
        shift = schedule["shifts"][change["shift_id"]]
        assert shift["employee_id"] == change["from"]
        shift["employee_id"] = change["to"]
    elif kind == "change_shift":
        shift = schedule["shifts"][change["shift_id"]]
        shift["end"] = change["end"]
        shift["paid_hours"] = change["paid_hours"]
    elif kind == "add_shift":
        schedule["shifts"][change["shift"]["shift_id"]] = dict(change["shift"])
    else:
        raise ValueError(kind)


def apply_event(schedule, event):
    kind = event["type"]
    if kind == "reply_yes":
        return rules.book(schedule, event["employee_id"], event["shift_id"])
    if kind == "manager_approves_exception":
        rules.approve_exception(schedule, event["manager_id"], event["employee_id"], event["shift_id"],
                                event["rule"], event["compensating_rest_by"])
        return rules.book(schedule, event["employee_id"], event["shift_id"])
    raise ValueError(kind)


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_rule_case(case):
    schedule = data.load_schedule()
    for change in case["changes_before"]:
        apply_change(schedule, change)
    assert len(case["events"]) == len(case["expected"])
    for event, expected in zip(case["events"], case["expected"]):
        result = apply_event(schedule, event)
        assert result["employee_id"] == expected["employee_id"]
        assert result["booked"] == expected["booked"], result
        assert result["broken_rules"] == expected["broken_rules"], result
        assert result.get("reason") == expected.get("reason"), result
        if "exception" in expected:
            assert result["exception"] == expected["exception"]
        if result["booked"]:
            assert schedule["shifts"][event["shift_id"]]["employee_id"] == expected["employee_id"]


def test_ac_1_2_candidates_for_vacant_demo_shift():
    schedule = data.load_schedule()
    rules.set_vacant(schedule, "2026-12-13_sodermalm_opening")
    assert rules.candidates(schedule, "2026-12-13_sodermalm_opening") == ["E01", "E04", "E07", "E09", "E14"]


def test_ac_1_4_t8_books_only_after_approval():
    case = next(c for c in CASES if c["id"] == "T8")
    schedule = data.load_schedule()
    for change in case["changes_before"]:
        apply_change(schedule, change)
    first = rules.book(schedule, "E14", "2026-12-13_sodermalm_opening")
    assert first["booked"] is False and first["broken_rules"] == ["R1"]
    assert schedule["shifts"]["2026-12-13_sodermalm_opening"]["employee_id"] is None
    rules.approve_exception(schedule, "E01", "E14", "2026-12-13_sodermalm_opening", "R1", "2026-12-20")
    second = rules.book(schedule, "E14", "2026-12-13_sodermalm_opening")
    assert second["booked"] is True
    assert schedule["shifts"]["2026-12-13_sodermalm_opening"]["employee_id"] == "E14"


def test_only_store_manager_can_approve_and_only_r1():
    schedule = data.load_schedule()
    with pytest.raises(PermissionError):
        rules.approve_exception(schedule, "E07", "E14", "2026-12-13_sodermalm_opening", "R1", "2026-12-20")
    with pytest.raises(ValueError):
        rules.approve_exception(schedule, "E01", "E14", "2026-12-13_sodermalm_opening", "R4", "2026-12-20")
