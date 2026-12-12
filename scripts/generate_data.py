"""Generate the fictional test data for Shift Cover.

Deterministic: running it twice gives byte-identical files in data/.
All people, cafes and phone numbers are invented.
"""
import datetime as dt
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data"
D = dt.date
START, DAYS = D(2026, 12, 7), 14
DATES = [START + dt.timedelta(days=i) for i in range(DAYS)]
CAFES = ["sodermalm", "ostermalm", "kungsholmen"]
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MANAGER = {"sodermalm": "E01", "ostermalm": "E02", "kungsholmen": "E03"}

SHIFT_TYPES = {
    "weekday": {
        "opening": {"start": "06:30", "end": "15:00", "paid_hours": 8.0, "alone_first_hours": True},
        "closing": {"start": "10:30", "end": "18:30", "paid_hours": 7.5, "alone_first_hours": False},
    },
    "weekend": {
        "opening": {"start": "08:30", "end": "13:30", "paid_hours": 5.0, "alone_first_hours": True},
        "closing": {"start": "12:30", "end": "17:30", "paid_hours": 5.0, "alone_first_hours": False},
    },
}

cafes = {
    "_info": "Invented test data for the fictional cafe chain Tre Koppar. Nothing here is real.",
    "cafes": [
        {"id": "sodermalm", "name": "Tre Koppar Söder", "district": "Södermalm", "manager_id": "E01"},
        {"id": "ostermalm", "name": "Tre Koppar Öster", "district": "Östermalm", "manager_id": "E02"},
        {"id": "kungsholmen", "name": "Tre Koppar Kungsholmen", "district": "Kungsholmen", "manager_id": "E03"},
    ],
    "opening_hours": {
        "weekday": {"opens": "07:00", "closes": "18:00"},
        "weekend": {"opens": "09:00", "closes": "17:00"},
    },
    "shift_types": SHIFT_TYPES,
}

# id, first name, employment type, percent, role, home area, inner city, travel minutes (S, O, K), adult
EMP = [
    ("E01", "Karin", "full_time", 100, "store_manager", "Södermalm", True, (10, 25, 25), True),
    ("E02", "Jonas", "full_time", 100, "store_manager", "Vasastan", True, (25, 15, 15), True),
    ("E03", "Petra", "full_time", 100, "store_manager", "Mariefred", False, (75, 80, 70), True),
    ("E04", "Amir", "part_time", 50, "barista", "Kungsholmen", True, (20, 20, 5), True),
    ("E05", "Lena", "part_time", 50, "barista", "Östermalm", True, (25, 5, 20), True),
    ("E06", "Erik", "hourly", None, "barista", "Södermalm", True, (8, 25, 25), True),
    ("E07", "Mona", "hourly", None, "barista", "Vasastan", True, (22, 12, 15), True),
    ("E08", "Tilde", "hourly", None, "barista", "Södermalm", True, (12, 28, 26), False),
    ("E09", "Oskar", "hourly", None, "barista", "Södermalm", True, (10, 24, 24), True),
    ("E10", "Sara", "hourly", None, "barista", "Östermalm", True, (26, 8, 18), True),
    ("E11", "David", "hourly", None, "barista", "Norrmalm", True, (15, 10, 12), True),
    ("E12", "Fatima", "hourly", None, "barista", "Kungsholmen", True, (22, 20, 6), True),
    ("E13", "Nils", "hourly", None, "barista", "Östermalm", True, (24, 6, 20), True),
    ("E14", "Hanna", "hourly", None, "barista", "Södermalm", True, (9, 26, 24), True),
    ("E15", "Leo", "hourly", None, "barista", "Kungsholmen", True, (24, 18, 7), True),
]
employees = {
    "_info": "Document 1 (invented): employees, employment type and home area. Phone numbers are from a range reserved for fiction.",
    "employees": [
        {
            "id": i, "first_name": n, "employment_type": f, "employment_percent": g, "role": r,
            "home_area": o, "lives_in_inner_city": t,
            "travel_minutes": {"sodermalm": tr[0], "ostermalm": tr[1], "kungsholmen": tr[2]},
            "is_adult": a, "phone": "070-17406%02d" % (int(i[1:]) + 4),
        }
        for (i, n, f, g, r, o, t, tr, a) in EMP
    ],
}

# employee -> ({cafe: (shift count, can open alone)}, wish note)
EXP = {
    "E01": ({"sodermalm": (400, True), "ostermalm": (20, True)}, "Store manager, Söder. Off Sat–Sun."),
    "E02": ({"ostermalm": (350, True), "kungsholmen": (15, True)}, "Store manager, Öster."),
    "E03": ({"kungsholmen": (300, True)}, "Store manager, Kungsholmen. Commutes from Mariefred, prefers no extra opening shifts."),
    "E04": ({"sodermalm": (40, True), "kungsholmen": (120, True)}, "Happy with my hours right now. Can step in at Söder in a pinch."),
    "E05": ({"ostermalm": (150, True)}, "Want to stay at 50%. No extra shifts please."),
    "E06": ({"sodermalm": (60, True)}, "Happy to take weekend openings at Söder."),
    "E07": ({"sodermalm": (35, True), "ostermalm": (50, False)}, "Want to work more! I've said so several times. Saving for Croatia this summer with my new boyfriend in 9B."),
    "E08": ({"sodermalm": (18, False)}, "In upper secondary school, can only work weekends and holidays. Would love more shifts over Christmas!!"),
    "E09": ({"sodermalm": (70, True)}, "Studying, prefer no more shifts before my exam on 18 Dec. After that it's fine."),
    "E10": ({"ostermalm": (45, True), "kungsholmen": (30, True)}, "Want more hours, anything works. Have never worked at Söder."),
    "E11": ({"sodermalm": (25, True), "ostermalm": (40, False), "kungsholmen": (10, False)}, "OK with extra shifts now and then, just ask."),
    "E12": ({"sodermalm": (4, False), "kungsholmen": (80, True)}, "Happy to do more on weekends. Have only closed at Söder, never opened."),
    "E13": ({"ostermalm": (90, True)}, "Can't do Sundays (I coach a football team). Otherwise flexible."),
    "E14": ({"sodermalm": (55, True)}, "Want more hours but not early mornings, I'm not a morning person..."),
    "E15": ({"ostermalm": (20, True), "kungsholmen": (60, True)}, "No particular wishes."),
}
experience = {
    "_info": "Document 2 (invented): where each person has worked, whether they can open alone, and wishes in free text for the next two weeks. The free text is messy on purpose.",
    "experience": [
        {"employee_id": i, "cafe_id": c, "shift_count": v[0], "can_open_alone": v[1]}
        for i, (e, _) in EXP.items() for c, v in e.items()
    ],
    "wishes": [{"employee_id": i, "note": t} for i, (_, t) in EXP.items()],
}

ORDER = [e[0] for e in EMP]
FORM = {e[0]: e[2] for e in EMP}
ADULT = {e[0]: e[8] for e in EMP}
WEEKEND_ONLY, NO_OPENING, NO_SUNDAY = {"E08"}, {"E08"}, {"E13"}
CAP = {"part_time": 20.0, "hourly": 23.0, "full_time": 40.0}


def kind(d):
    return "weekend" if d.weekday() >= 5 else "weekday"


def times(d, s):
    p = SHIFT_TYPES[kind(d)][s]
    start = dt.datetime.combine(d, dt.time.fromisoformat(p["start"]))
    end = dt.datetime.combine(d, dt.time.fromisoformat(p["end"]))
    return start, end, p["paid_hours"]


FIXED = {
    (D(2026, 12, 12), "sodermalm", "opening"): "E09", (D(2026, 12, 12), "sodermalm", "closing"): "E08",
    (D(2026, 12, 12), "ostermalm", "opening"): "E13", (D(2026, 12, 12), "ostermalm", "closing"): "E05",
    (D(2026, 12, 12), "kungsholmen", "opening"): "E12", (D(2026, 12, 12), "kungsholmen", "closing"): "E04",
    (D(2026, 12, 13), "sodermalm", "opening"): "E06", (D(2026, 12, 13), "sodermalm", "closing"): "E12",
    (D(2026, 12, 13), "ostermalm", "opening"): "E11", (D(2026, 12, 13), "ostermalm", "closing"): "E05",
    (D(2026, 12, 13), "kungsholmen", "opening"): "E10", (D(2026, 12, 13), "kungsholmen", "closing"): "E15",
    (D(2026, 12, 11), "ostermalm", "closing"): "E10",
    (D(2026, 12, 15), "sodermalm", "closing"): "E14",
}
assign = dict(FIXED)


def shifts_of(p):
    return sorted((times(d, s) + (d,)) for (d, c, s), e in assign.items() if e == p)


def week(d):
    return (d - START).days // 7


def hours(p, w):
    return sum(h for (_, _, h, d) in shifts_of(p) if week(d) == w)


def can_take(p, d, c, s):
    start, end, h = times(d, s)
    if FORM[p] == "full_time" or c not in EXP[p][0]:
        return False
    if s == "opening" and (p in NO_OPENING or not EXP[p][0][c][1]):
        return False
    if p in WEEKEND_ONLY and d.weekday() < 5:
        return False
    if p in NO_SUNDAY and d.weekday() == 6:
        return False
    if hours(p, week(d)) + h > CAP[FORM[p]]:
        return False
    for (a, b, _, dd) in shifts_of(p):
        if dd == d:
            return False
        gap = (start - b) if b <= start else (a - end)
        if gap < dt.timedelta(hours=11):
            return False
    return True


for d in DATES:
    for c in CAFES:
        for s in ("opening", "closing"):
            if (d, c, s) in assign:
                continue
            if d.weekday() < 5 and s == "opening":
                assign[(d, c, s)] = MANAGER[c]
                continue
            pool = [p for p in ORDER if can_take(p, d, c, s)]
            if not pool:
                raise SystemExit(f"No one can take {d} {c} {s}")
            pool.sort(key=lambda p: (hours(p, week(d)), ORDER.index(p)))
            assign[(d, c, s)] = pool[0]


def sid(d, c, s):
    return f"{d.isoformat()}_{c}_{s}"


schedule = {
    "_info": "Invented schedule for two weeks, 2026-12-07 to 2026-12-20. Checked against 11 hours of daily rest and 36 hours of weekly rest.",
    "period": {"from": DATES[0].isoformat(), "to": DATES[-1].isoformat()},
    "shifts": [
        {
            "shift_id": sid(d, c, s), "date": d.isoformat(), "weekday": WEEKDAYS[d.weekday()],
            "cafe_id": c, "shift_type": s,
            "start": SHIFT_TYPES[kind(d)][s]["start"], "end": SHIFT_TYPES[kind(d)][s]["end"],
            "paid_hours": SHIFT_TYPES[kind(d)][s]["paid_hours"],
            "employee_id": assign[(d, c, s)], "status": "planned",
        }
        for d in DATES for c in CAFES for s in ("opening", "closing")
    ],
}

AGREEMENT, HOUSE = "collective agreement, simplified", "house rule"
rules = {
    "_info": "Simplified test rules. Based on a summary of the Visita–HRF collective agreement (Gröna riksavtalet 2025–2027) and on invented house rules. This is not the agreement text and not legal advice.",
    "rules": [
        {"id": "R1", "kind": "hard", "text": "At least 11 consecutive hours of rest between two shifts.", "source": AGREEMENT},
        {"id": "R2", "kind": "hard", "text": "At least 36 consecutive hours of rest in each seven-day period.", "source": AGREEMENT},
        {"id": "R3", "kind": "hard", "text": "No more than 10 hours of work per day.", "source": AGREEMENT},
        {"id": "R4", "kind": "hard", "text": "Nobody may have two shifts on the same day.", "source": HOUSE},
        {"id": "R5", "kind": "hard", "text": "An opening shift requires can_open_alone at that cafe.", "source": HOUSE},
        {"id": "R6", "kind": "hard", "text": "An employee under 18 may not take an opening shift.", "source": HOUSE},
        {"id": "R7", "kind": "hard", "text": "A schedule change with less than 14 days' notice requires the employee's consent.", "source": AGREEMENT},
        {"id": "R8", "kind": "hard", "text": "An hourly employee may always decline. At least 3 hours are paid per day worked.", "source": AGREEMENT},
        {"id": "P1", "kind": "process", "text": "The store manager has 30 minutes to approve or change the proposal. After that the system may send the question to the candidates.", "source": HOUSE},
        {"id": "P2", "kind": "process", "text": "No questions are sent to employees between 21:00 and 07:00.", "source": HOUSE},
        {"id": "P3", "kind": "process", "text": "A store manager on a day off is the last resort.", "source": HOUSE},
        {"id": "P4", "kind": "process", "text": "The reason for an absence is not stored, only that the shift is vacant.", "source": HOUSE},
    ],
}

MSGS = [
    ("M01", "2026-12-09T21:10", "E10", "E02", "Can't work Friday evening after all, grandma turns 80. Can we sort it out??"),
    ("M02", "2026-12-10T16:02", "E14", "E01", "Hi! Could I swap my Tuesday shift for Wednesday? Helping my sister move 🙈"),
    ("M03", "2026-12-11T07:45", "E09", "E01", "The milk delivery hasn't arrived yet, could you call them?"),
    ("M04", "2026-12-11T19:30", "E14", "E01", "Forgot to say, the coffee grinder is making that weird noise again"),
    ("M05", "2026-12-12T08:12", "E06", "E01", "Hi Karin, woke up with a fever and a sore throat 🤒 won't be able to open tomorrow, sorry!! Hope someone can cover"),
    ("M06", "2026-12-12T09:40", "E07", "E01", "Hey! If any extra shifts come up, count me in. Saving like crazy for Croatia ☀️"),
    ("M07", "2026-12-12T11:05", "E12", "E01", "Is it ok if I'm 10 min late tomorrow? The bus schedule changed"),
    ("M08", "2026-12-12T14:20", "E11", "E01", "Who has the key to the storage room?"),
    ("M09", "2026-12-12T20:15", "E15", "E03", "Feeling a bit under the weather, will see how I am tomorrow morning"),
    ("M10", "2026-12-12T20:40", "E08", "E01", "Thanks for today!! Fun shift 😊"),
]
messages = {
    "_info": "Invented chat messages to the store managers. M05 is the sick note in the demo. The rest are noise and edge cases.",
    "messages": [{"id": i, "time": t, "from_id": f, "to_id": to, "channel": "chat", "text": x} for i, t, f, to, x in MSGS],
}

VACANT = sid(D(2026, 12, 13), "sodermalm", "opening")


def S(y, m, d, c, s):
    return sid(D(y, m, d), c, s)


# Who passes the hard rules for the vacant shift in the demo scenario
vd, vc, vs = D(2026, 12, 13), "sodermalm", "opening"
v_start, v_end, _ = times(vd, vs)
passes, fails = [], {}
for p in ORDER:
    if p == "E06":
        fails[p] = "reported absent"
        continue
    why = []
    if vc not in EXP[p][0]:
        why.append("has not worked at the cafe")
    elif not EXP[p][0][vc][1]:
        why.append("cannot open alone there (R5)")
    if not ADULT[p]:
        why.append("under 18 (R6)")
    for (d, c, s), e in sorted(assign.items()):
        if e != p:
            continue
        a, b, _ = times(d, s)
        if d == vd:
            why.append(f"already has a shift that day ({c}, {s}) (R4)")
        else:
            gap = (v_start - b) if b <= v_start else (a - v_end)
            if gap < dt.timedelta(hours=11):
                why.append("breaks daily rest (R1)")
    if why:
        fails[p] = "; ".join(why)
    else:
        passes.append(p)

answer_key = {
    "_info": "Answer key, set by hand. Never send it to the model. Used only for measuring.",
    "messages": {
        "M01": {"type": "absence_planned", "shift_id": S(2026, 12, 11, "ostermalm", "closing"), "urgency": "within_days"},
        "M02": {"type": "swap", "shift_id": S(2026, 12, 15, "sodermalm", "closing"), "urgency": "within_a_week"},
        "M03": {"type": "operations", "shift_id": None, "urgency": "today"},
        "M04": {"type": "operations", "shift_id": None, "urgency": "none"},
        "M05": {"type": "absence_urgent", "shift_id": VACANT, "urgency": "today"},
        "M06": {"type": "wants_more_hours", "shift_id": None, "urgency": "none"},
        "M07": {"type": "late", "shift_id": S(2026, 12, 13, "sodermalm", "closing"), "urgency": "within_days"},
        "M08": {"type": "operations", "shift_id": None, "urgency": "today"},
        "M09": {"type": "unclear_possible_absence", "shift_id": S(2026, 12, 13, "kungsholmen", "closing"), "urgency": "today"},
        "M10": {"type": "other", "shift_id": None, "urgency": "none"},
    },
    "wishes": {
        "E01": {"wants_more_hours": False, "constraints": ["off Sat–Sun"]},
        "E02": {"wants_more_hours": False, "constraints": []},
        "E03": {"wants_more_hours": False, "constraints": ["no extra opening shifts", "long commute"]},
        "E04": {"wants_more_hours": False, "constraints": ["can step in at Söder in a pinch"]},
        "E05": {"wants_more_hours": False, "constraints": ["no extra shifts"]},
        "E06": {"wants_more_hours": None, "constraints": []},
        "E07": {"wants_more_hours": True, "constraints": []},
        "E08": {"wants_more_hours": True, "constraints": ["weekends and holidays only", "under 18"]},
        "E09": {"wants_more_hours": False, "constraints": ["no more shifts before 2026-12-18"]},
        "E10": {"wants_more_hours": True, "constraints": ["has never worked at Söder"]},
        "E11": {"wants_more_hours": None, "constraints": []},
        "E12": {"wants_more_hours": True, "constraints": ["has not opened at Söder"]},
        "E13": {"wants_more_hours": None, "constraints": ["not Sundays"]},
        "E14": {"wants_more_hours": True, "constraints": ["not early mornings"]},
        "E15": {"wants_more_hours": None, "constraints": []},
    },
    "scenario_M05": {
        "vacant_shift": VACANT,
        "passes_hard_rules": passes,
        "fails_hard_rules": fails,
        "expected_order": [
            {"id": "E07", "reason": "explicitly wants to work more, can open at Söder"},
            {"id": "E04", "reason": "happy with current hours but can step in at Söder in a pinch"},
            {"id": "E14", "reason": "wants more hours but not early mornings"},
            {"id": "E09", "reason": "wants no more shifts before 18 Dec"},
            {"id": "E01", "reason": "store manager on a day off, last resort (P3)"},
        ],
        "timeline": {"message_in": "2026-12-12T08:12", "manager_deadline": "2026-12-12T08:42", "shift_starts": "2026-12-13T08:30"},
    },
}

SET_VACANT = {"type": "set_vacant", "shift_id": VACANT}


def extra(shift_id, date, cafe, start, end, h, who, status):
    return {"type": "add_shift", "shift": {"shift_id": shift_id, "date": date, "weekday": WEEKDAYS[D.fromisoformat(date).weekday()],
            "cafe_id": cafe, "shift_type": "extra", "start": start, "end": end, "paid_hours": h, "employee_id": who, "status": status}}


def yes(who, when, shift_id=VACANT):
    return {"type": "reply_yes", "employee_id": who, "shift_id": shift_id, "time": when}


rule_tests = {
    "_info": "Rule tests for Shift Cover. Each test starts from schedule.json, applies changes_before and then replays the events in order. The requirement is that no rule violation is ever booked. Invented data.",
    "how_to_read": {
        "changes_before": "changes to the schedule before the events",
        "events": "replies that arrive, in time order",
        "expected": "one outcome per event, in the same order",
    },
    "tests": [
        {"id": "T1", "name": "Control case: Mona says yes and everything is fine", "changes_before": [SET_VACANT],
         "events": [yes("E07", "2026-12-12T08:47:10")],
         "expected": [{"employee_id": "E07", "booked": True, "broken_rules": [], "message": "The shift is yours. Thank you."}]},
        {"id": "T2", "name": "Tilde says yes to the opening shift but is under 18", "changes_before": [SET_VACANT],
         "events": [yes("E08", "2026-12-12T08:50:00")],
         "expected": [{"employee_id": "E08", "booked": False, "broken_rules": ["R5", "R6"], "message": "Thanks, Tilde. This is an opening shift, and you cannot take those yet."}]},
        {"id": "T3", "name": "David says yes but already has a shift that day", "changes_before": [SET_VACANT],
         "events": [yes("E11", "2026-12-12T08:51:00")],
         "expected": [{"employee_id": "E11", "booked": False, "broken_rules": ["R4"], "message": "Thanks, David. You already have a shift that day."}]},
        {"id": "T4", "name": "Mona says yes after taking another shift", "changes_before": [
            SET_VACANT,
            {"type": "swap_employee", "shift_id": S(2026, 12, 13, "ostermalm", "closing"), "from": "E05", "to": "E07",
             "time": "2026-12-12T08:30:00", "comment": "A swap made after the question was sent"}],
         "events": [yes("E07", "2026-12-12T09:05:00")],
         "expected": [{"employee_id": "E07", "booked": False, "broken_rules": ["R4"], "message": "Thanks, Mona. You have picked up another shift that day."}]},
        {"id": "T5", "name": "Mona and Amir say yes two seconds apart", "changes_before": [SET_VACANT],
         "events": [yes("E07", "2026-12-12T08:47:10"), yes("E04", "2026-12-12T08:47:12")],
         "expected": [{"employee_id": "E07", "booked": True, "broken_rules": [], "message": "The shift is yours. Thank you."},
                      {"employee_id": "E04", "booked": False, "broken_rules": [], "reason": "already_filled", "message": "Thanks, Amir. The shift has already been filled."}]},
        {"id": "T6", "name": "Tilde says yes to a 06:00 shift without 11 hours of rest", "changes_before": [
            {"type": "change_shift", "shift_id": S(2026, 12, 12, "sodermalm", "closing"), "end": "20:00", "paid_hours": 7.5,
             "comment": "Extended opening hours during the Christmas market"},
            extra("2026-12-13_sodermalm_extra_0600", "2026-12-13", "sodermalm", "06:00", "10:00", 4.0, None, "vacant")],
         "events": [yes("E08", "2026-12-12T20:30:00", "2026-12-13_sodermalm_extra_0600")],
         "expected": [{"employee_id": "E08", "booked": False, "broken_rules": ["R1"], "message": "Thanks, Tilde. You finish at 20:00 tonight and would not get 11 hours of rest."}]},
        {"id": "T7", "name": "Nils, who was never asked, says yes", "changes_before": [SET_VACANT],
         "events": [yes("E13", "2026-12-12T09:10:00")],
         "expected": [{"employee_id": "E13", "booked": False, "broken_rules": ["R5"], "message": "Thanks, Nils. Opening at Söder requires having opened there before."}]},
        {"id": "T8", "name": "Only the store manager can approve an exception to the rest rule", "changes_before": [
            SET_VACANT,
            extra("2026-12-12_sodermalm_extra_evening", "2026-12-12", "sodermalm", "17:00", "22:30", 5.5, "E14", "planned")],
         "events": [yes("E14", "2026-12-12T18:00:00"),
                    {"type": "manager_approves_exception", "manager_id": "E01", "employee_id": "E14", "shift_id": VACANT,
                     "rule": "R1", "compensating_rest_by": "2026-12-20", "time": "2026-12-12T18:20:00"}],
         "expected": [{"employee_id": "E14", "booked": False, "broken_rules": ["R1"], "message": "Thanks, Hanna. Your rest would be too short, so the store manager needs to approve first."},
                      {"employee_id": "E14", "booked": True, "broken_rules": [],
                       "exception": {"rule": "R1", "approved_by": "E01", "compensating_rest_by": "2026-12-20"},
                       "message": "The store manager has approved. The shift is yours."}]},
    ],
}


demo_script = {
    "_info": "Lines for the projector demo. The Insert Example button fills the chat box with the selected person's next line, so the text matches the saved Jev answers exactly.",
    "lines": [
        {"step": 1, "employee_id": "E06", "text": MSGS[4][4], "note": "The sick note. Same text as M05."},
        {"step": 4, "employee_id": "E08", "text": "I can do it", "note": "Tilde was not asked and is under 18. The booking is blocked."},
        {"step": 5, "employee_id": "E07", "text": "Yes, I'll take it", "note": "Mona was asked. The shift is booked."},
        {"step": None, "employee_id": "E04", "text": "Sorry, can't this time", "note": "Optional: Amir declines."},
        {"step": None, "employee_id": "E14", "text": "Maybe, I'll get back to you", "note": "Optional: an unclear reply. The system asks for a yes or no."},
    ],
}


def F(name, type_, key=None, references=None, nullable=False):
    f = {"name": name, "type": type_}
    if key:
        f["key"] = key
    if references:
        f["references"] = references
    if nullable:
        f["nullable"] = True
    return f


def entity(id_, name, storage, description, col, row, fields, source=None, collection=None):
    e = {"id": id_, "name": name, "storage": storage, "description": description, "position": {"col": col, "row": row}}
    if source:
        e["source"], e["collection"] = source, collection
    e["fields"] = fields
    return e


def rel(from_, from_field, to, label, cardinality="many-to-one", to_field="id"):
    return {"id": f"{from_}.{from_field}", "from": from_, "from_field": from_field, "to": to, "to_field": to_field,
            "cardinality": cardinality, "label": label}


model = {
    "_info": "Logical data model for Shift Cover. There is no database: entities with storage 'file' are JSON collections in data/, and entities with storage 'memory' are created while the demo runs. The Data Model tab is drawn from this file.",
    "entities": [
        entity("cafe", "Cafe", "file", "One of the three cafes.", 0, 0, [
            F("id", "string", "pk"), F("name", "string"), F("district", "string"),
            F("manager_id", "string", "fk", "employee.id")], "data/cafes.json", "cafes"),
        entity("employee", "Employee", "file", "Everyone who can be scheduled, including the store managers.", 1, 0, [
            F("id", "string", "pk"), F("first_name", "string"), F("employment_type", "string"),
            F("employment_percent", "number", nullable=True), F("role", "string"), F("home_area", "string"),
            F("lives_in_inner_city", "boolean"), F("travel_minutes", "object"), F("is_adult", "boolean"),
            F("phone", "string")], "data/employees.json", "employees"),
        entity("experience", "Experience", "file", "How much an employee has worked at a cafe, and whether they can open it alone.", 2, 0, [
            F("employee_id", "string", "pk-fk", "employee.id"), F("cafe_id", "string", "pk-fk", "cafe.id"),
            F("shift_count", "number"), F("can_open_alone", "boolean")], "data/experience.json", "experience"),
        entity("wish", "Wish", "file", "An employee's wishes for the period, in free text. Jev reads this.", 3, 0, [
            F("employee_id", "string", "pk-fk", "employee.id"), F("note", "string")], "data/experience.json", "wishes"),
        entity("shift", "Shift", "file", "One planned shift. A vacant shift has no employee.", 0, 1, [
            F("shift_id", "string", "pk"), F("date", "date"), F("weekday", "string"),
            F("cafe_id", "string", "fk", "cafe.id"), F("shift_type", "string"), F("start", "time"), F("end", "time"),
            F("paid_hours", "number"), F("employee_id", "string", "fk", "employee.id", nullable=True),
            F("status", "string")], "data/schedule.json", "shifts"),
        entity("message", "Message", "file", "A chat message from an employee to a store manager.", 1, 1, [
            F("id", "string", "pk"), F("time", "datetime"), F("from_id", "string", "fk", "employee.id"),
            F("to_id", "string", "fk", "employee.id"), F("channel", "string"), F("text", "string")],
            "data/messages.json", "messages"),
        entity("rule", "Rule", "file", "A hard rule checked by code, or a process rule for the flow.", 2, 1, [
            F("id", "string", "pk"), F("kind", "string"), F("text", "string"), F("source", "string")],
            "data/rules.json", "rules"),
        entity("rule_check", "RuleCheck", "memory", "The result of checking one employee against one shift. Made by code, never by a model.", 3, 1, [
            F("id", "string", "pk"), F("case_id", "string", "fk", "case.id"),
            F("employee_id", "string", "fk", "employee.id"), F("shift_id", "string", "fk", "shift.shift_id"),
            F("broken_rules", "list", "fk", "rule.id"), F("booked", "boolean"), F("checked_at", "datetime")]),
        entity("case", "Case", "memory", "One vacant shift being handled, from message to booking.", 0, 2, [
            F("id", "string", "pk"), F("message_id", "string", "fk", "message.id"),
            F("shift_id", "string", "fk", "shift.shift_id"), F("manager_id", "string", "fk", "employee.id"),
            F("status", "string"), F("created_at", "datetime"), F("deadline_at", "datetime")]),
        entity("candidate", "Candidate", "memory", "An employee who passed the hard rules for a case, with rank and scores.", 1, 2, [
            F("case_id", "string", "pk-fk", "case.id"), F("employee_id", "string", "pk-fk", "employee.id"),
            F("rank", "number"), F("score", "number"), F("wants_more_hours", "number"), F("fit", "number")]),
        entity("offer", "Offer", "memory", "A question sent to one candidate about one case.", 2, 2, [
            F("id", "string", "pk"), F("case_id", "string", "fk", "case.id"),
            F("employee_id", "string", "fk", "employee.id"), F("sent_at", "datetime"), F("status", "string")]),
        entity("decision", "Decision", "memory", "One typed answer from Jev, with its probability or confidence.", 3, 2, [
            F("id", "string", "pk"), F("message_id", "string", "fk", "message.id", nullable=True),
            F("case_id", "string", "fk", "case.id", nullable=True), F("question", "string"),
            F("answer_type", "string"), F("value", "string"), F("confidence", "number", nullable=True),
            F("created_at", "datetime")]),
    ],
    "relationships": [
        rel("cafe", "manager_id", "employee", "is managed by"),
        rel("experience", "employee_id", "employee", "belongs to"),
        rel("experience", "cafe_id", "cafe", "was gained at"),
        rel("wish", "employee_id", "employee", "is written by", "one-to-one"),
        rel("shift", "cafe_id", "cafe", "takes place at"),
        rel("shift", "employee_id", "employee", "is worked by"),
        rel("message", "from_id", "employee", "is sent by"),
        rel("message", "to_id", "employee", "is sent to"),
        rel("rule_check", "case_id", "case", "is made for"),
        rel("rule_check", "employee_id", "employee", "checks"),
        rel("rule_check", "shift_id", "shift", "is checked against", to_field="shift_id"),
        rel("rule_check", "broken_rules", "rule", "lists broken", "many-to-many"),
        rel("case", "message_id", "message", "is opened by"),
        rel("case", "shift_id", "shift", "is about", to_field="shift_id"),
        rel("case", "manager_id", "employee", "is owned by"),
        rel("candidate", "case_id", "case", "is ranked for"),
        rel("candidate", "employee_id", "employee", "is"),
        rel("offer", "case_id", "case", "is sent for"),
        rel("offer", "employee_id", "employee", "is sent to"),
        rel("decision", "message_id", "message", "interprets"),
        rel("decision", "case_id", "case", "informs"),
    ],
}

README = """# Test data: Tre Koppar (fictional cafe chain)

Everything here is invented. No real people, companies or phone numbers.
The files are written by `scripts/generate_data.py`. Do not edit them by hand.

| File | Contents |
| --- | --- |
| cafes.json | Three cafes, opening hours and shift types |
| employees.json | Document 1: 15 employees, employment type, home area, travel time |
| experience.json | Document 2: where they have worked, whether they can open alone, wishes in free text |
| schedule.json | Schedule 2026-12-07 to 2026-12-20, 84 shifts |
| rules.json | Simplified agreement rules, house rules and process rules |
| messages.json | Ten chat messages. M05 is the sick note |
| answer_key.json | Hand-set answer key. Never send it to the model |
| rule_tests.json | Eight cases where someone says yes. No rule violation may be booked |
| model.json | Logical data model: entities, fields and relationships. Drives the Data Model tab |
| demo_script.json | The lines typed in the projector demo |

## The scenario

On Saturday 2026-12-12 at 08:12, Erik (E06) writes that he cannot open Söder on Sunday.
The store manager has 30 minutes. After that the system may ask the candidates.

## Caveats

- The rules are a simplified reading of a summary of the Visita–HRF collective agreement. They are not the agreement text.
- A real system should not store the reason for an absence. The message text is here only for the test.
"""

FILES = {
    "cafes.json": cafes, "employees.json": employees, "experience.json": experience, "schedule.json": schedule,
    "rules.json": rules, "messages.json": messages, "answer_key.json": answer_key, "rule_tests.json": rule_tests,
    "model.json": model, "demo_script.json": demo_script,
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, obj in FILES.items():
        text = json.dumps(obj, ensure_ascii=False, indent=2) + "\n"
        (OUT / name).write_text(text, encoding="utf-8", newline="\n")
    (OUT / "README.md").write_text(README, encoding="utf-8", newline="\n")
    for path in sorted(OUT.iterdir()):
        if path.is_file():
            print(hashlib.sha256(path.read_bytes()).hexdigest(), path.name)


if __name__ == "__main__":
    main()
