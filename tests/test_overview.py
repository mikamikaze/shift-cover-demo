"""The Overview tab: three cafes over three days, filled shifts from the live schedule and a sick risk from Jev."""
import os

import pytest

os.environ.setdefault("DEMO_OFFLINE", "1")

from app import jev, server  # noqa: E402
from tests.test_story import play_to_the_end  # noqa: E402


@pytest.fixture
def client():
    app = server.create_app()
    app.testing = True
    with app.test_client() as c:
        c.post("/api/reset")
        yield c


def cell(overview, cafe_id, date):
    cafe = [c for c in overview["cafes"] if c["id"] == cafe_id][0]
    return [x for x in cafe["cells"] if x["date"] == date][0]


def test_overview_shows_three_days_from_the_clock_day(client):
    overview = client.get("/api/overview").get_json()
    assert [d["date"] for d in overview["days"]] == ["2026-12-12", "2026-12-13", "2026-12-14"]
    assert overview["days"][0]["label"].startswith("Sat")
    assert [c["id"] for c in overview["cafes"]] == ["sodermalm", "ostermalm", "kungsholmen"]
    for cafe in overview["cafes"]:
        assert len(cafe["cells"]) == 3
        for x in cafe["cells"]:
            assert x["filled"] == 2 and x["total"] == 2
            assert 0 <= x["risk"] <= 1
            assert [s["filled"] for s in x["shifts"]] == [True, True]
            assert not any("name" in s or "employee_id" in s for s in x["shifts"])


def test_overview_follows_the_flow(client):
    client.post("/api/story", json={"action": "start"})
    client.post("/api/clock", json={"action": "pause"})
    client.post("/api/clock", json={"action": "set", "time": "2026-12-11T15:46"})  # plays the jump to Saturday 08:09
    client.post("/api/clock", json={"action": "step", "minutes": 2})  # Erik's sick note at 08:10
    overview = client.get("/api/overview").get_json()
    sunday = cell(overview, "sodermalm", "2026-12-13")
    assert sunday["filled"] == 1 and sunday["total"] == 2
    assert [s["filled"] for s in sunday["shifts"]] == [False, True]
    assert 0 <= sunday["risk"] <= 1
    play_to_the_end(client)
    sunday = cell(client.get("/api/overview").get_json(), "sodermalm", "2026-12-13")
    assert sunday["filled"] == 2 and 0 <= sunday["risk"] <= 1


def test_overview_window_moves_with_the_clock(client):
    client.post("/api/clock", json={"action": "set", "time": "2026-12-14T09:00"})
    overview = client.get("/api/overview").get_json()
    assert [d["date"] for d in overview["days"]] == ["2026-12-14", "2026-12-15", "2026-12-16"]


def test_overview_tab_is_first_and_selected(client):
    page = client.get("/").get_data(as_text=True)
    first_tab = page[page.index("data-tab="):page.index("</button>", page.index("data-tab="))]
    assert 'data-tab="overview"' in first_tab and "Overview" in first_tab
    assert 'aria-selected="true" data-tab="overview"' in page
    assert 'aria-selected="false" data-tab="live"' in page
    assert '<section class="panel" data-panel="overview">' in page
    assert 'data-panel="live" hidden' in page


@pytest.mark.skipif(not jev.is_offline(), reason="online, Jev would answer")
def test_overview_risk_is_null_not_an_error_offline(client, tmp_path, monkeypatch):
    monkeypatch.setattr(jev, "CACHE_DIR", tmp_path)
    response = client.get("/api/overview")
    assert response.status_code == 200
    assert all(x["risk"] is None for c in response.get_json()["cafes"] for x in c["cells"])


def test_overview_logs_one_jev_row_per_cafe_and_day_once(client):
    client.get("/api/overview")
    client.get("/api/overview")
    rows = [e for e in client.get("/api/state").get_json()["log"] if "Sick risk" in e["text"]]
    assert len(rows) == 9
    assert all(e["tag"] == "JEV" and 0 <= e["probability"] <= 1 for e in rows)
    assert "Tre Koppar Söder" in rows[0]["text"] and "Sat" in rows[0]["text"]
