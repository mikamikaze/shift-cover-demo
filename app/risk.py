"""Sick risk per cafe and day: one Jev noul, read from the roster's load and wish notes.

A signal for the Overview tab, never a rule. Nothing here books, ranks or excludes anyone.
The state holds no minute of the clock, so the saved answer is found offline whenever the roster is the same.
"""
import datetime as dt

from app import data, jev

_cafes = data.load_cafes()
_employees = data.load_employees()
_wishes = data.load_wishes()

QUESTIONS = {
    "sick_risk": {
        "type": "noul",
        "instructions": "Someone on this roster reports sick or cannot work that day.",
        "criteria": {
            "true": "A heavy week, many days in a row, a late shift right before an early one, or a note that speaks of strain or being stretched thin.",
            "false": "A normal load and nothing in the notes speaks of strain.",
        },
    },
}


def day_before(date):
    return (dt.date.fromisoformat(date) - dt.timedelta(days=1)).isoformat()


def roster(schedule, cafe_id, date):
    """The shifts at a cafe on a date, in start order, staffed or not."""
    shifts = [s for s in schedule["shifts"].values() if s["cafe_id"] == cafe_id and s["date"] == date]
    return sorted(shifts, key=lambda s: s["start"])


def _shifts_of(schedule, employee_id):
    return {s["date"]: s for s in schedule["shifts"].values() if s["employee_id"] == employee_id}


def hours_in_week(schedule, employee_id, date):
    day = dt.date.fromisoformat(date)
    monday = day - dt.timedelta(days=day.weekday())
    sunday = monday + dt.timedelta(days=6)
    return float(sum(s["paid_hours"] for d, s in _shifts_of(schedule, employee_id).items()
                     if monday <= dt.date.fromisoformat(d) <= sunday))


def days_in_a_row(schedule, employee_id, date):
    """Days with a shift, counted back from the date while there is no day off."""
    worked, count, day = _shifts_of(schedule, employee_id), 0, date
    while day in worked:
        count += 1
        day = day_before(day)
    return count


def late_shift_before_early(schedule, employee_id, date):
    worked = _shifts_of(schedule, employee_id)
    before, today = worked.get(day_before(date)), worked.get(date)
    return bool(before and today and before["shift_type"] == "closing" and today["shift_type"] == "opening")


def build_request(schedule, cafe_id, date):
    """The state and the one question for a cafe and a day."""
    day = dt.date.fromisoformat(date)
    people = []
    for shift in roster(schedule, cafe_id, date):
        if not shift["employee_id"]:
            continue
        employee_id = shift["employee_id"]
        people.append({
            "person": _employees[employee_id]["first_name"],
            "shift": f"{shift['start']}-{shift['end']}, {shift['shift_type']} shift",
            "hours_planned_this_week": hours_in_week(schedule, employee_id, date),
            "days_in_a_row": days_in_a_row(schedule, employee_id, date),
            "late_shift_before_early": late_shift_before_early(schedule, employee_id, date),
            "wish_note": _wishes.get(employee_id, ""),
        })
    state = {"cafe": _cafes[cafe_id]["name"], "day": f"{day:%A} {day:%Y-%m-%d}", "roster": people}
    return state, QUESTIONS


def sick_risk(schedule, cafe_id, date):
    """Jev's probability that someone on the roster reports sick. 0.0 for an empty roster. None offline without a saved answer.

    Not memoised here: the server remembers each roster it has read, and reset forgets them.
    """
    state, questions = build_request(schedule, cafe_id, date)
    if not state["roster"]:
        return 0.0
    try:
        return jev.ask_jev(state, questions)["sick_risk"]["noul"]
    except jev.JevOfflineError:
        return None
