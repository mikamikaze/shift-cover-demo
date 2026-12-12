"""The hard rules, in plain Python. No model is ever asked whether a rule is met.

R1  At least 11 hours between the end of one shift and the start of the next, on different days.
R2  Every calendar week (Monday to Sunday) holds one unbroken gap of 36 hours; week edges count.
R3  At most 10 paid hours per calendar day.
R4  Never two shifts on the same calendar day.
R5  An opening shift requires can_open_alone at that cafe.
R6  Nobody under 18 takes an opening shift.
The rules are checked for the person with the new shift included.
"""
import datetime as dt

from app import data

DAILY_REST = dt.timedelta(hours=11)
WEEKLY_REST = dt.timedelta(hours=36)
MAX_PAID_HOURS_PER_DAY = 10.0
EXCEPTION_RULES = {"R1"}

_employees = data.load_employees()
_experience = data.load_experience()


def _date(shift):
    return dt.date.fromisoformat(shift["date"])


def _span(shift):
    day = _date(shift)
    return (dt.datetime.combine(day, dt.time.fromisoformat(shift["start"])),
            dt.datetime.combine(day, dt.time.fromisoformat(shift["end"])))


def _shifts_with(schedule, employee_id, shift_id):
    """The person's shifts, with the shift in question included once."""
    mine = [s for s in schedule["shifts"].values() if s["employee_id"] == employee_id and s["shift_id"] != shift_id]
    return mine + [schedule["shifts"][shift_id]]


def _week_of(day):
    monday = day - dt.timedelta(days=day.weekday())
    return monday, monday + dt.timedelta(days=7)


def _r1(new, others):
    start, end = _span(new)
    for other in others:
        if _date(other) == _date(new):
            continue
        o_start, o_end = _span(other)
        gap = start - o_end if o_end <= start else o_start - end
        if gap < DAILY_REST:
            return True
    return False


def _r2(new, mine):
    monday, next_monday = _week_of(_date(new))
    spans = sorted(_span(s) for s in mine if monday <= _date(s) < next_monday)
    edges = [dt.datetime.combine(monday, dt.time())] + [e for _, e in spans]
    nexts = [s for s, _ in spans] + [dt.datetime.combine(next_monday, dt.time())]
    return max(n - e for e, n in zip(edges, nexts)) < WEEKLY_REST


def _r3(new, mine):
    return sum(s["paid_hours"] for s in mine if _date(s) == _date(new)) > MAX_PAID_HOURS_PER_DAY


def _r4(new, others):
    return any(_date(o) == _date(new) for o in others)


def _r5(new, employee_id):
    row = _experience.get((employee_id, new["cafe_id"]))
    return new["shift_type"] == "opening" and not (row and row["can_open_alone"])


def _r6(new, employee_id):
    return new["shift_type"] == "opening" and not _employees[employee_id]["is_adult"]


def check(schedule, employee_id, shift_id):
    """The ids of the rules the person would break by taking the shift, in rule order."""
    mine = _shifts_with(schedule, employee_id, shift_id)
    new, others = mine[-1], mine[:-1]
    broken = {
        "R1": _r1(new, others),
        "R2": _r2(new, mine),
        "R3": _r3(new, mine),
        "R4": _r4(new, others),
        "R5": _r5(new, employee_id),
        "R6": _r6(new, employee_id),
    }
    return [rule for rule, is_broken in broken.items() if is_broken]


def set_vacant(schedule, shift_id):
    """The holder reports absent. The shift is vacant and the absent person is not a candidate."""
    shift = schedule["shifts"][shift_id]
    shift["absent_employee_id"] = shift["employee_id"]
    shift["employee_id"] = None
    shift["status"] = "vacant"
    return shift


def candidates(schedule, shift_id):
    """Everyone who passes the rules for a vacant shift, in employee order."""
    shift = schedule["shifts"][shift_id]
    return [e for e in _employees
            if e != shift.get("absent_employee_id") and not check(schedule, e, shift_id)]


def _exception_for(schedule, employee_id, shift_id):
    for x in schedule["exceptions"]:
        if x["employee_id"] == employee_id and x["shift_id"] == shift_id:
            return x
    return None


def book(schedule, employee_id, shift_id):
    """Check the rules at this moment and book only if the shift is still vacant. The first valid yes wins."""
    shift = schedule["shifts"][shift_id]
    result = {"employee_id": employee_id, "shift_id": shift_id, "booked": False, "broken_rules": []}
    if shift["employee_id"] is not None:
        result["reason"] = "already_filled"
        return result
    exception = _exception_for(schedule, employee_id, shift_id)
    broken = [r for r in check(schedule, employee_id, shift_id) if not (exception and r == exception["rule"])]
    result["broken_rules"] = broken
    if broken:
        return result
    shift["employee_id"] = employee_id
    shift["status"] = "booked"
    result["booked"] = True
    if exception:
        result["exception"] = {"rule": exception["rule"], "approved_by": exception["approved_by"],
                               "compensating_rest_by": exception["compensating_rest_by"]}
    return result


def approve_exception(schedule, manager_id, employee_id, shift_id, rule, compensating_rest_by):
    """Only a store manager can approve an exception, and only to R1. The compensating rest date is kept."""
    if _employees.get(manager_id, {}).get("role") != "store_manager":
        raise PermissionError(f"{manager_id} is not a store manager and cannot approve an exception")
    if rule not in EXCEPTION_RULES:
        raise ValueError(f"No exception can be approved to {rule}")
    exception = {"rule": rule, "approved_by": manager_id, "employee_id": employee_id, "shift_id": shift_id,
                 "compensating_rest_by": compensating_rest_by}
    schedule["exceptions"].append(exception)
    return exception
