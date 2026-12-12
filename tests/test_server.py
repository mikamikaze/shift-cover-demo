"""The Flask server, driven with the test client. Runs against saved Jev answers."""
import json
import os
from pathlib import Path

import pytest

os.environ.setdefault("DEMO_OFFLINE", "1")  # offline by default; DEMO_OFFLINE=0 fills the cache once

from app import server  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LINES = {l["employee_id"]: l["text"] for l in json.loads((ROOT / "data" / "demo_script.json").read_text(encoding="utf-8"))["lines"]}
SHIFT = "2026-12-13_sodermalm_opening"


@pytest.fixture
def client():
    app = server.create_app()
    app.testing = True
    with app.test_client() as c:
        c.post("/api/reset")
        yield c


def post(client, path, **body):
    r = client.post(path, json=body)
    assert r.status_code == 200, r.data
    return r.get_json()


def test_demo_script(client):
    state = post(client, "/api/message", person_id="E06", text=LINES["E06"])
    case = state["case"]
    assert case["status"] == "WAITING_FOR_MANAGER"
    assert case["shift_id"] == SHIFT
    assert [c["employee_id"] for c in case["candidates"]][0] == "E07"
    assert state["metric"] is None

    state = post(client, "/api/clock", action="step", minutes=30)
    case = state["case"]
    assert case["status"] == "QUESTIONS_SENT"
    assert len([o for o in case["offers"] if o["status"] == "sent"]) == 3

    state = post(client, "/api/message", person_id="E08", text=LINES["E08"])
    assert state["case"]["status"] == "QUESTIONS_SENT"
    blocked = [e for e in state["log"] if e["blocked"]]
    assert blocked and blocked[-1]["rules"] == ["R5", "R6"]

    state = post(client, "/api/message", person_id="E07", text=LINES["E07"])
    assert state["case"]["status"] == "BOOKED"
    assert state["metric"] == 30


def test_reset(client):
    post(client, "/api/message", person_id="E06", text=LINES["E06"])
    post(client, "/api/clock", action="step", minutes=5)
    state = post(client, "/api/reset")
    assert state["chat"] == []
    assert state["log"] == []
    assert state["case"] is None
    assert state["clock"]["label"].endswith("08:10")
    assert state["clock"]["running"] is False
    assert server.STATE["flow"].schedule["shifts"][SHIFT]["employee_id"] == "E06"


def test_no_key_in_responses(client, monkeypatch):
    secret = "sk-or-v1-0123456789abcdef-test-secret"
    monkeypatch.setenv("OPENROUTER_API_KEY", secret)
    texts = [client.get("/").get_data(as_text=True)]
    texts.append(client.get("/static/app.js").get_data(as_text=True))
    texts.append(client.get("/static/app.css").get_data(as_text=True))
    texts.append(json.dumps(post(client, "/api/message", person_id="E06", text=LINES["E06"])))
    texts.append(json.dumps(post(client, "/api/clock", action="step", minutes=30)))
    texts.append(json.dumps(post(client, "/api/message", person_id="E07", text=LINES["E07"])))
    texts.append(json.dumps(client.get("/api/state").get_json()))
    for text in texts:
        assert secret not in text
        assert "sk-or" not in text


def test_state_shape(client):
    state = client.get("/api/state").get_json()
    assert set(state) >= {"clock", "metric", "chat", "case", "cases", "log", "people", "demo_lines", "copy"}
    assert len(state["people"]) == 15
    assert state["people"][0] == {"id": "E01", "name": "Karin", "role": "store manager"}


def test_clock_runs_one_demo_minute_per_wall_second(client, monkeypatch):
    wall = [1000.0]
    monkeypatch.setattr(server.STATE["clock"], "_wall", lambda: wall[0])
    post(client, "/api/clock", action="start")
    wall[0] += 30
    state = client.get("/api/state").get_json()
    assert state["clock"]["label"].endswith("08:40")
    post(client, "/api/clock", action="pause")
    wall[0] += 100
    assert client.get("/api/state").get_json()["clock"]["label"].endswith("08:40")


def test_manager_approve_and_change(client):
    post(client, "/api/message", person_id="E06", text=LINES["E06"])
    state = post(client, "/api/manager", action="change", order=["E09", "E04", "E14", "E07", "E01"])
    assert state["case"]["status"] == "QUESTIONS_SENT"
    assert [o["employee_id"] for o in state["case"]["offers"]] == ["E09", "E04", "E14"]
    post(client, "/api/reset")
    post(client, "/api/message", person_id="E06", text=LINES["E06"])
    state = post(client, "/api/manager", action="approve")
    assert state["case"]["status"] == "QUESTIONS_SENT"
    assert state["metric"] == 0


def test_jev_error_becomes_a_log_row_not_a_crash(client, monkeypatch):
    from app import interpret

    def boom(*args, **kwargs):
        raise server.jev.JevOfflineError("DEMO_OFFLINE=1 and no saved answer exists")
    monkeypatch.setattr(interpret, "interpret", boom)
    state = post(client, "/api/message", person_id="E06", text=LINES["E06"])
    assert state["case"] is None
    assert state["log"][-1]["blocked"] is True
    assert "Jev could not be asked" in state["log"][-1]["text"]
