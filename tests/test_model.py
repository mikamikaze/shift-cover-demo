"""The Data Model tab is drawn from data/model.json and nothing else."""
import copy as copy_module
import json
import os
from pathlib import Path

import pytest

os.environ.setdefault("DEMO_OFFLINE", "1")

from app import server  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MODEL = json.loads((ROOT / "data" / "model.json").read_text(encoding="utf-8"))


@pytest.fixture
def client():
    app = server.create_app()
    app.testing = True
    with app.test_client() as c:
        yield c


def test_model_endpoint(client):
    model = client.get("/api/model").get_json()
    assert len(model["entities"]) == 12
    assert len(model["relationships"]) == 21
    assert model["_info"] == MODEL["_info"]


def test_model_matches_data():
    for entity in MODEL["entities"]:
        if entity["storage"] != "file":
            continue
        rows = json.loads((ROOT / entity["source"]).read_text(encoding="utf-8"))[entity["collection"]]
        names = [f["name"] for f in entity["fields"]]
        for row in rows:
            assert list(row) == names, (entity["id"], list(row), names)


def test_relationships_are_valid():
    entities = {e["id"]: e for e in MODEL["entities"]}
    for r in MODEL["relationships"]:
        assert r["from"] in entities and r["to"] in entities, r["id"]
        from_field = next(f for f in entities[r["from"]]["fields"] if f["name"] == r["from_field"])
        assert any(f["name"] == r["to_field"] for f in entities[r["to"]]["fields"]), r["id"]
        assert from_field["references"] == f"{r['to']}.{r['to_field']}", r["id"]


def test_model_is_data_driven(client, tmp_path, monkeypatch):
    bigger = copy_module.deepcopy(MODEL)
    bigger["entities"].append({
        "id": "extra", "name": "Extra", "storage": "memory", "description": "A test entity.",
        "position": {"col": 4, "row": 0},
        "fields": [{"name": "id", "type": "string", "key": "pk"},
                   {"name": "cafe_id", "type": "string", "key": "fk", "references": "cafe.id"}],
    })
    bigger["relationships"].append({
        "id": "extra.cafe_id", "from": "extra", "from_field": "cafe_id", "to": "cafe", "to_field": "id",
        "cardinality": "many-to-one", "label": "points at",
    })
    path = tmp_path / "model.json"
    path.write_text(json.dumps(bigger), encoding="utf-8")
    monkeypatch.setenv("MODEL_PATH", str(path))
    model = client.get("/api/model").get_json()
    assert len(model["entities"]) == 13
    assert len(model["relationships"]) == 22


def test_no_model_names_in_code():
    for name in ("app/static/app.js", "app/templates/index.html"):
        text = (ROOT / name).read_text(encoding="utf-8")
        for word in ("RuleCheck", "shift_count", "can_open_alone", "employment_percent"):
            assert word not in text, (name, word)
