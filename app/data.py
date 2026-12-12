"""Load the file-backed data in data/. The answer key is never loaded here: only tests and measure scripts may read it."""
import copy
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _read(name):
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def load_cafes():
    """Cafe id -> cafe."""
    return {c["id"]: c for c in _read("cafes.json")["cafes"]}


def load_employees():
    """Employee id -> employee, in file order."""
    return {e["id"]: e for e in _read("employees.json")["employees"]}


def load_experience():
    """(employee id, cafe id) -> experience row."""
    return {(x["employee_id"], x["cafe_id"]): x for x in _read("experience.json")["experience"]}


def load_wishes():
    """Employee id -> wish note in free text."""
    return {w["employee_id"]: w["note"] for w in _read("experience.json")["wishes"]}


def load_rules():
    """Rule id -> rule."""
    return {r["id"]: r for r in _read("rules.json")["rules"]}


def load_messages():
    """The ten chat messages, in file order."""
    return _read("messages.json")["messages"]


def load_schedule():
    """A fresh, mutable schedule: shifts by id, plus the exceptions approved for it."""
    shifts = {s["shift_id"]: copy.deepcopy(s) for s in _read("schedule.json")["shifts"]}
    return {"shifts": shifts, "exceptions": []}
