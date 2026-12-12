"""Step 0: the generated test data is complete and byte-identical to the plan."""
import hashlib
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

EXPECTED_SHA256 = {
    "README.md": "6eb097092d5f58d59b84e3f0fbd752114a9064c08e46e9ea475c4f7215a74ebb",
    "answer_key.json": "1a22c8459556344d7c301967513638323c90b66a5a09a77445b471b1ecc4de3a",
    "cafes.json": "5f3d87e00d534fcb5e276d1a0b274fe6b3a60d0a9a4633a738e00579dc79c93c",
    "demo_script.json": "fda082250f41354ec5a00780b321fe14b5555b4af70a0c1edc0928315485fdc4",
    "employees.json": "03fa8c1a7c0a6bdc964b8f89f7c4c37f5c3094a401c3e0a613dadd5bd35911f4",
    "experience.json": "38772886a7f9f04438fb66f8862ef3c8f492a0ffa10f8465c2e24ff371a3cd1a",
    "messages.json": "54c0f0c6952d57ddf45b40c7ff638b231e608acd3c94f808b78cad5caf94b0e0",
    "model.json": "1e97bddec5337678f74b0a5dcc5c49b257e61dd03c8874eaf721a6c0d96745bc",
    "rule_tests.json": "88e54e9ed8ab76218fde34338956233745491891a377cf918b04390ec95f50ce",
    "rules.json": "0f9573ee25cdc458aaac07ed35c1f98fe530a691858314243e01e5ed8640a9ec",
    "schedule.json": "3ad551b7b194be2c47d4997368be9b05a9f73f69849a088188a5a7069b06e7b5",
}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def test_eleven_files_present():
    assert sorted(p.name for p in DATA.iterdir() if p.is_file()) == sorted(EXPECTED_SHA256)


def test_every_json_file_parses():
    for name in EXPECTED_SHA256:
        if name.endswith(".json"):
            assert isinstance(load(name), dict), name


def test_checksums_match_plan():
    for name, expected in EXPECTED_SHA256.items():
        actual = hashlib.sha256((DATA / name).read_bytes()).hexdigest()
        assert actual == expected, f"{name}: {actual} != {expected}"


def test_counts_ac_0_4():
    assert len(load("schedule.json")["shifts"]) == 84
    assert len(load("employees.json")["employees"]) == 15
    assert len(load("messages.json")["messages"]) == 10
    assert len(load("rules.json")["rules"]) == 12
    assert len(load("rule_tests.json")["tests"]) == 8
    model = load("model.json")
    assert len(model["entities"]) == 12
    assert len(model["relationships"]) == 21
