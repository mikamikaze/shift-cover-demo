"""Jev reads each candidate's wishes in free text. Code computes the score and ranks.

One call per candidate who passed the rules, with two questions. The weights live in app/config.py.
A store manager on a day off is always placed last (P3). Equal scores: fewest planned hours that week first.
"""
import datetime as dt

from app import config, data, jev

_cafes = data.load_cafes()
_employees = data.load_employees()
_experience = data.load_experience()
_wishes = data.load_wishes()

FIT_CRITERIA = [
    "unsuitable: the person's wishes or situation rule this shift out, for example the time of day, the weekday or the cafe",
    "hesitant: the person might take it, but something in their wishes speaks against this particular shift",
    "good_fit: nothing in the person's wishes speaks against this shift, or they have asked for shifts like it",
]


def _plain_shift(shift):
    day = dt.date.fromisoformat(shift["date"])
    cafe = _cafes[shift["cafe_id"]]["name"]
    return f"{day:%A} {day:%Y-%m-%d} {shift['start']}-{shift['end']}, {shift['shift_type']} shift at {cafe}"


def build_request(schedule, shift_id, employee_id):
    """The state and the two questions for one candidate."""
    shift = schedule["shifts"][shift_id]
    person = _employees[employee_id]
    row = _experience.get((employee_id, shift["cafe_id"]))
    state = {
        "shift": _plain_shift(shift),
        "person": person["first_name"],
        "wish_note": _wishes.get(employee_id, ""),
        "travel_minutes_to_cafe": person["travel_minutes"][shift["cafe_id"]],
        "earlier_shifts_at_cafe": row["shift_count"] if row else 0,
    }
    questions = {
        "wants_more_hours": {
            "type": "noul",
            "instructions": "The person wants to work more shifts than planned during this period.",
            "criteria": {"true": "They say they want more hours, extra shifts or more work right now.",
                         "false": "They are content with their hours, want fewer, or say nothing about wanting more."},
        },
        "fit": {
            "type": "score",
            "instructions": "How well does this particular shift suit the person, given their wishes, its time of day, its weekday and its cafe?",
            "criteria": FIT_CRITERIA,
        },
    }
    return state, questions


def assess(schedule, shift_id, employee_id):
    """Jev's two answers for one candidate: a probability and an expected fit level from 0 to 2."""
    state, questions = build_request(schedule, shift_id, employee_id)
    answers = jev.ask_jev(state, questions)
    return {"wants_more_hours": answers["wants_more_hours"]["noul"], "fit": answers["fit"]["score"]}


def score(wants_more_hours, fit):
    return config.WEIGHT_WANTS_MORE_HOURS * wants_more_hours + config.WEIGHT_FIT * fit / (len(config.FIT_LEVELS) - 1)


def planned_hours_in_week(schedule, employee_id, shift_id):
    """Paid hours already planned for the person in the calendar week of the shift."""
    day = dt.date.fromisoformat(schedule["shifts"][shift_id]["date"])
    monday = day - dt.timedelta(days=day.weekday())
    sunday = monday + dt.timedelta(days=6)
    return sum(s["paid_hours"] for s in schedule["shifts"].values()
               if s["employee_id"] == employee_id and monday <= dt.date.fromisoformat(s["date"]) <= sunday)


def is_last_resort(employee_id):
    return _employees[employee_id]["role"] == "store_manager"


def rank(schedule, shift_id, candidate_ids):
    """The candidates in order, best first, with the numbers behind each place."""
    rows = []
    for employee_id in candidate_ids:
        state, _ = build_request(schedule, shift_id, employee_id)
        answers = assess(schedule, shift_id, employee_id)
        rows.append({
            "employee_id": employee_id,
            "note": state["wish_note"],
            "earlier_shifts_at_cafe": state["earlier_shifts_at_cafe"],
            "travel_minutes": state["travel_minutes_to_cafe"],
            "wants_more_hours": answers["wants_more_hours"],
            "fit": answers["fit"],
            "score": score(answers["wants_more_hours"], answers["fit"]),
            "last_resort": is_last_resort(employee_id),
            "planned_hours_week": planned_hours_in_week(schedule, employee_id, shift_id),
        })
    rows.sort(key=lambda r: (r["last_resort"], -r["score"], r["planned_hours_week"], r["employee_id"]))
    for place, row in enumerate(rows, start=1):
        row["rank"] = place
    return rows
