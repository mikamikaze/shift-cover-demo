"""Unit tests of our own for R2 (36 hours of weekly rest) and R3 (10 paid hours per day)."""
from app import data, rules

MONA = "E07"


def extra(shift_id, date, start, end, paid_hours, employee_id):
    return {"shift_id": shift_id, "date": date, "weekday": "", "cafe_id": "sodermalm", "shift_type": "extra",
            "start": start, "end": end, "paid_hours": paid_hours, "employee_id": employee_id, "status": "planned"}


def clear_week(schedule, employee_id, dates):
    for shift in schedule["shifts"].values():
        if shift["employee_id"] == employee_id and shift["date"] in dates:
            shift["employee_id"] = None


WEEK2 = [f"2026-12-{d}" for d in range(14, 21)]


def test_r2_no_36_hour_gap_in_the_week_is_broken():
    schedule = data.load_schedule()
    clear_week(schedule, MONA, WEEK2)
    for date in WEEK2[:6]:  # Monday to Saturday, 09:00-18:00 every day
        schedule["shifts"][f"x_{date}"] = extra(f"x_{date}", date, "09:00", "18:00", 9.0, MONA)
    schedule["shifts"]["x_sun"] = extra("x_sun", "2026-12-20", "09:00", "18:00", 9.0, None)
    assert rules.check(schedule, MONA, "x_sun") == ["R2"]


def test_r2_week_boundaries_count_as_rest():
    schedule = data.load_schedule()
    clear_week(schedule, MONA, WEEK2)
    for date in WEEK2[2:6]:  # Wednesday to Saturday: Monday 00:00 to Wednesday 09:00 is 57 hours
        schedule["shifts"][f"x_{date}"] = extra(f"x_{date}", date, "09:00", "18:00", 9.0, MONA)
    schedule["shifts"]["x_sun"] = extra("x_sun", "2026-12-20", "09:00", "18:00", 9.0, None)
    assert rules.check(schedule, MONA, "x_sun") == []


def test_r3_more_than_10_paid_hours_in_one_day_is_broken():
    schedule = data.load_schedule()
    clear_week(schedule, MONA, WEEK2)
    schedule["shifts"]["x_long"] = extra("x_long", "2026-12-16", "06:00", "17:00", 10.5, None)
    assert rules.check(schedule, MONA, "x_long") == ["R3"]


def test_r3_exactly_10_paid_hours_is_allowed():
    schedule = data.load_schedule()
    clear_week(schedule, MONA, WEEK2)
    schedule["shifts"]["x_ten"] = extra("x_ten", "2026-12-16", "06:00", "16:30", 10.0, None)
    assert rules.check(schedule, MONA, "x_ten") == []


def test_r3_and_r4_when_a_second_shift_pushes_the_day_over_10_hours():
    schedule = data.load_schedule()
    clear_week(schedule, MONA, WEEK2)
    schedule["shifts"]["x_am"] = extra("x_am", "2026-12-16", "06:00", "12:00", 6.0, MONA)
    schedule["shifts"]["x_pm"] = extra("x_pm", "2026-12-16", "13:00", "18:00", 5.0, None)
    assert rules.check(schedule, MONA, "x_pm") == ["R3", "R4"]
