"""Jev decides what a chat message is and which shift it concerns.

One call, four small questions. Code combines the answers. Nothing from the answer key is sent.
"""
import datetime as dt

from app import data, jev

TYPES = {
    "absence_urgent": "The sender cannot work a planned shift that starts within about a day, so a replacement is needed now.",
    "absence_planned": "The sender cannot work a planned shift that is more than a day away, so there is time to plan.",
    "swap": "The sender wants to exchange one of their shifts for another day or time.",
    "late": "The sender will come to their shift, but later than it starts.",
    "wants_more_hours": "The sender offers to take extra shifts or says they want more work.",
    "operations": "A practical matter about running the cafe, such as deliveries, equipment, supplies or keys.",
    "unclear_possible_absence": "The sender hints that they might not be able to work, but has not said they cannot.",
    "other": "Anything else, such as thanks, small talk or a message that fits none of the above.",
}
URGENCY = ["none", "within_a_week", "within_days", "today"]
UPCOMING_DAYS = 7

_cafes = data.load_cafes()
_employees = data.load_employees()


def _when(time_text):
    return dt.datetime.fromisoformat(time_text)


PARTS_OF_DAY = [(5, "night"), (12, "morning"), (17, "afternoon"), (22, "evening"), (24, "night")]


def part_of_day(moment):
    return next(name for limit, name in PARTS_OF_DAY if moment.hour < limit)


def _plain_time(moment):
    """Weekday, date and part of day. Not the minute: the demo must find the saved answer whenever a line is typed."""
    return f"{moment:%A} {moment:%Y-%m-%d}, {part_of_day(moment)}"


def _plain_shift(shift):
    day = dt.date.fromisoformat(shift["date"])
    cafe = _cafes[shift["cafe_id"]]["name"]
    return f"{day:%A} {day:%Y-%m-%d} {shift['start']}-{shift['end']}, {shift['shift_type']} shift at {cafe}"


def upcoming_shifts(schedule, employee_id, moment):
    """The sender's shifts from the day of the message through the next seven days, in time order."""
    first, last = moment.date(), moment.date() + dt.timedelta(days=UPCOMING_DAYS)
    mine = [s for s in schedule["shifts"].values()
            if s["employee_id"] == employee_id and first <= dt.date.fromisoformat(s["date"]) <= last]
    return sorted(mine, key=lambda s: (s["date"], s["start"]))


def build_request(message, schedule, vacant_shift_id=None):
    """The state and the four questions for one message. With a vacant shift, a fifth: does the sender offer to take it?"""
    moment = _when(message["time"])
    sender = _employees[message["from_id"]]
    shifts = upcoming_shifts(schedule, message["from_id"], moment)
    state = {
        "message": message["text"],
        "sent_at": _plain_time(moment),
        "sender": f"{sender['first_name']}, {sender['role'].replace('_', ' ')}",
        "sender_upcoming_shifts": [f"{_plain_shift(s)} (id {s['shift_id']})" for s in shifts]
        or ["none in the next seven days"],
    }
    if vacant_shift_id:
        state["vacant_shift_being_covered"] = _plain_shift(schedule["shifts"][vacant_shift_id])
    shift_options = {s["shift_id"]: _plain_shift(s) for s in shifts}
    shift_options["no_shift"] = "The message is not about one specific planned shift of the sender."
    questions = {
        "is_absence": {
            "type": "noul",
            "instructions": "The sender says they will not be able to work a shift they are planned for.",
            "criteria": {"true": "The sender cannot work a planned shift.",
                         "false": "The sender can work, or the message is about something else."},
        },
        "type": {
            "type": "choice",
            "instructions": "What kind of message is this?",
            "criteria": TYPES,
        },
        "urgency": {
            "type": "score",
            "instructions": "How soon does someone need to act on this message?",
            "criteria": URGENCY,
        },
        "which_shift": {
            "type": "choice",
            "instructions": "Which of the sender's planned shifts does the message concern?",
            "criteria": shift_options,
        },
    }
    if vacant_shift_id:
        questions["offers_to_take"] = {
            "type": "noul",
            "instructions": "The sender offers to take the vacant shift that is being covered.",
            "criteria": {"true": "The sender says they can take, cover or do the vacant shift.",
                         "false": "The sender does not offer to take it, or talks about something else."},
        }
    return state, questions


def _level(answer, levels):
    probabilities = answer.get("probabilities")
    if probabilities:
        index = max(probabilities, key=probabilities.get)
        return levels[int(index)]
    return levels[min(len(levels) - 1, max(0, round(answer["score"])))]


def interpret(message, schedule, vacant_shift_id=None):
    """What the message is, which shift it concerns, and how sure Jev is."""
    state, questions = build_request(message, schedule, vacant_shift_id)
    answers = jev.ask_jev(state, questions)
    kind = answers["type"]
    shift = answers["which_shift"]
    shift_id = shift["choice"] if shift["choice"] in schedule["shifts"] else None
    return {
        "message_id": message["id"],
        "is_absence": answers["is_absence"]["noul"],
        "type": kind["choice"],
        "type_probability": kind.get("probabilities", {}).get(kind["choice"], kind.get("confidence", 0.0)),
        "urgency": _level(answers["urgency"], URGENCY),
        "shift_id": shift_id,
        "shift_probability": shift.get("probabilities", {}).get(shift["choice"], shift.get("confidence", 0.0)),
        "offers_to_take": answers["offers_to_take"]["noul"] if "offers_to_take" in answers else None,
        "answers": answers,
    }
