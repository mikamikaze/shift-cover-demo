"""The Jev client: request shape, answer parsing, cache and offline mode. No network is used."""
import json

import pytest

from app import jev

FAKE_KEY = "sk-or-v1-fake-key-for-tests-only"


class FakeResponse:
    def __init__(self, status_code, body):
        self.status_code = status_code
        self._body = body
        self.text = json.dumps(body)

    def json(self):
        return self._body


def make_response(answers):
    return {"id": "dec_123", "model": "typesafe/jev-1.13", "answers": answers,
            "usage": {"input_tokens": 10, "output_tokens": 0}}


@pytest.fixture
def online(monkeypatch, tmp_path):
    """A fake network, an empty cache and a fake key."""
    calls = []
    monkeypatch.setattr(jev, "CACHE_DIR", tmp_path)
    monkeypatch.setenv("OPENROUTER_API_KEY", FAKE_KEY)
    monkeypatch.setenv("JEV_MODEL", "typesafe/jev-1.13")
    monkeypatch.delenv("DEMO_OFFLINE", raising=False)

    def fake_post(url, headers=None, json=None, timeout=None):
        calls.append({"url": url, "headers": headers, "json": json, "timeout": timeout})
        return calls_response[0]

    calls_response = [FakeResponse(200, make_response({"q": {"type": "noul", "noul": 0.9}}))]
    monkeypatch.setattr(jev.requests, "post", fake_post)
    return calls, calls_response


STATE = {"message": "Hi, I am sick and cannot open tomorrow"}
QUESTIONS = {"q": {"type": "noul", "instructions": "The sender cannot work a planned shift.",
                   "criteria": {"true": "They cannot work", "false": "Anything else"}}}


def test_request_shape(online):
    calls, _ = online
    jev.ask_jev(STATE, QUESTIONS)
    assert len(calls) == 1
    call = calls[0]
    assert call["url"] == "https://openrouter.ai/api/alpha/decisions"
    assert call["headers"]["Authorization"] == f"Bearer {FAKE_KEY}"
    assert call["headers"]["Content-Type"] == "application/json"
    assert call["json"] == {"model": "typesafe/jev-1.13", "state": STATE, "questions": QUESTIONS}
    assert call["timeout"] == 15


def test_parses_noul(online):
    _, response = online
    response[0] = FakeResponse(200, make_response({"q": {"type": "noul", "noul": 0.93, "confidence": 0.8}}))
    answers = jev.ask_jev(STATE, QUESTIONS)
    assert answers["q"]["noul"] == 0.93


def test_parses_choice(online):
    _, response = online
    response[0] = FakeResponse(200, make_response({"kind": {
        "type": "choice", "choice": "absence_urgent", "confidence": 0.7,
        "probabilities": {"absence_urgent": 0.7, "other": 0.3}}}))
    answers = jev.ask_jev(STATE, {"kind": {"type": "choice", "instructions": "What is it", "criteria": {
        "absence_urgent": "Cannot work soon", "other": "Anything else"}}})
    assert answers["kind"]["choice"] == "absence_urgent"
    assert answers["kind"]["probabilities"]["absence_urgent"] == 0.7


def test_parses_score(online):
    _, response = online
    response[0] = FakeResponse(200, make_response({"urgency": {
        "type": "score", "score": 1.89, "confidence": 0.84,
        "probabilities": {"0": 0.0, "1": 0.11, "2": 0.89}, "legend": {"0": "none", "1": "soon", "2": "today"}}}))
    answers = jev.ask_jev(STATE, {"urgency": {"type": "score", "instructions": "How urgent",
                                              "criteria": ["none", "soon", "today"]}})
    assert answers["urgency"]["score"] == 1.89
    assert answers["urgency"]["legend"]["2"] == "today"


def test_second_identical_call_uses_cache(online, tmp_path):
    calls, _ = online
    first = jev.ask_jev(STATE, QUESTIONS)
    second = jev.ask_jev(STATE, QUESTIONS)
    assert first == second
    assert len(calls) == 1
    assert len(list(tmp_path.glob("*.json"))) == 1


def test_different_state_is_a_different_cache_entry(online, tmp_path):
    calls, _ = online
    jev.ask_jev(STATE, QUESTIONS)
    jev.ask_jev({"message": "Who has the key?"}, QUESTIONS)
    assert len(calls) == 2
    assert len(list(tmp_path.glob("*.json"))) == 2


def test_cache_holds_no_key(online, tmp_path):
    jev.ask_jev(STATE, QUESTIONS)
    for path in tmp_path.glob("*.json"):
        assert FAKE_KEY not in path.read_text(encoding="utf-8")
        assert "sk-or" not in path.read_text(encoding="utf-8")


def test_offline_with_cached_answer_uses_no_network(online, monkeypatch):
    calls, _ = online
    jev.ask_jev(STATE, QUESTIONS)
    monkeypatch.setenv("DEMO_OFFLINE", "1")
    monkeypatch.setattr(jev.requests, "post", lambda *a, **k: pytest.fail("network used in offline mode"))
    assert jev.ask_jev(STATE, QUESTIONS)["q"]["noul"] == 0.9


def test_offline_with_empty_cache_is_a_clear_error(online, monkeypatch):
    monkeypatch.setenv("DEMO_OFFLINE", "1")
    monkeypatch.setattr(jev.requests, "post", lambda *a, **k: pytest.fail("network used in offline mode"))
    with pytest.raises(jev.JevOfflineError) as info:
        jev.ask_jev(STATE, QUESTIONS)
    assert "DEMO_OFFLINE" in str(info.value)
    assert "cache/jev" in str(info.value)


def test_non_200_is_a_clear_error_without_the_key(online):
    _, response = online
    response[0] = FakeResponse(401, {"error": {"code": 401, "message": "Invalid credentials"}})
    with pytest.raises(jev.JevError) as info:
        jev.ask_jev(STATE, QUESTIONS)
    assert "401" in str(info.value)
    assert "Invalid credentials" in str(info.value)
    assert FAKE_KEY not in str(info.value)


def test_missing_key_is_a_clear_error(online, monkeypatch):
    calls, _ = online
    monkeypatch.delenv("OPENROUTER_API_KEY")
    with pytest.raises(jev.JevError) as info:
        jev.ask_jev(STATE, QUESTIONS)
    assert "OPENROUTER_API_KEY" in str(info.value)
    assert calls == []
