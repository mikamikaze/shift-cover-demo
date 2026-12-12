"""The Start Demo button plays a scripted story: Friday chatter, Erik's sick note, Karin approves, Mona is booked."""
import html
import json
import os
from pathlib import Path

import pytest

os.environ.setdefault("DEMO_OFFLINE", "1")

from app import server  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STORY = json.loads((ROOT / "app" / "demo_story.json").read_text(encoding="utf-8"))
DEMO_LINES = {l["employee_id"]: l["text"]
              for l in json.loads((ROOT / "data" / "demo_script.json").read_text(encoding="utf-8"))["lines"]}
RULES = json.loads((ROOT / "data" / "rules.json").read_text(encoding="utf-8"))["rules"]


@pytest.fixture
def client():
    app = server.create_app()
    app.testing = True
    with app.test_client() as c:
        c.post("/api/reset")
        yield c


def play_to_the_end(client):
    """Start the story and step the paused clock one minute at a time until every step has played."""
    state = client.post("/api/story", json={"action": "start"}).get_json()
    client.post("/api/clock", json={"action": "pause"})
    for _ in range(2000):
        if state["story"]["done"]:
            return state
        state = client.post("/api/clock", json={"action": "step", "minutes": 1}).get_json()
    raise AssertionError("the story did not finish")


def test_story_starts_on_friday_and_opens_no_case_before_erik(client):
    state = client.post("/api/story", json={"action": "start"}).get_json()
    assert state["clock"]["now"].startswith("2026-12-11T15:30")
    assert state["clock"]["running"] is True
    assert state["story"]["running"] is True
    client.post("/api/clock", json={"action": "pause"})
    state = client.post("/api/clock", json={"action": "set", "time": "2026-12-11T15:41"}).get_json()
    assert len(state["chat"]) == 4, [m["text"] for m in state["chat"]]
    assert state["cases"] == []
    assert [e["tag"] for e in state["log"]].count("JEV") == 4, state["log"]
    assert not any(e["blocked"] for e in state["log"])


def test_story_plays_to_a_booking_with_karin_approving_at_25_minutes(client):
    state = play_to_the_end(client)
    case = state["case"]
    assert case["status"] == "BOOKED"
    assert state["metric"] == 25
    approved = [e for e in state["log"] if "approved the proposal" in e["text"]]
    assert len(approved) == 1 and approved[0]["time"].endswith("T08:35:00")
    blocked = [e for e in state["log"] if e["blocked"]]
    assert len(blocked) == 1 and blocked[0]["rules"] == ["R5", "R6"]
    texts = [m["text"] for m in state["chat"]]
    assert "Take care Erik <333" in texts
    assert state["story"]["running"] is False


def test_story_erik_line_matches_the_demo_script():
    erik = [s for s in STORY["steps"] if s.get("person") == "E06"]
    assert len(erik) == 1 and erik[0]["text"] == DEMO_LINES["E06"]


def test_reset_stops_the_story(client):
    client.post("/api/story", json={"action": "start"})
    state = client.post("/api/reset").get_json()
    assert state["story"]["running"] is False and state["chat"] == []


def test_rules_tab_lists_every_rule_with_its_source(client):
    page = html.unescape(client.get("/").get_data(as_text=True))
    for rule in RULES:
        assert rule["id"] in page and rule["text"] in page and rule["source"] in page, rule["id"]


def test_flow_comparison_tab_is_on_the_page(client):
    page = client.get("/").get_data(as_text=True)
    assert 'data-panel="flows"' in page and 'data-panel="rules"' in page
    assert "Stopped here" in page
