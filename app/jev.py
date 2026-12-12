"""One function that asks Jev, with every answer saved so the demo runs offline.

Jev is a decision model on OpenRouter. It writes no text: it takes a state and typed
questions (noul, choice, score) and answers with probabilities, a choice or a scale level.
The key is read from the environment on the server. It is never logged, cached or echoed.
"""
import hashlib
import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

URL = "https://openrouter.ai/api/alpha/decisions"
DEFAULT_MODEL = "typesafe/jev-1.13"
TIMEOUT_SECONDS = 15
CACHE_DIR = Path(__file__).resolve().parent.parent / "cache" / "jev"


class JevError(Exception):
    """Jev could not be asked, or answered with an error."""


class JevOfflineError(JevError):
    """DEMO_OFFLINE=1 and no saved answer exists for this state and these questions."""


def model_name():
    return os.environ.get("JEV_MODEL") or DEFAULT_MODEL


def is_offline():
    return os.environ.get("DEMO_OFFLINE") == "1"


def _request_body(state, questions):
    return {"model": model_name(), "state": state, "questions": questions}


def cache_key(body):
    canonical = json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _cache_path(key):
    return CACHE_DIR / f"{key}.json"


def _read_cache(path):
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))["response"]


def _write_cache(path, body, response):
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    text = json.dumps({"request": body, "response": response}, ensure_ascii=False, indent=2) + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")


def _post(body):
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise JevError("OPENROUTER_API_KEY is not set. Put it in .env (see .env.example), or run with DEMO_OFFLINE=1.")
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    try:
        response = requests.post(URL, headers=headers, json=body, timeout=TIMEOUT_SECONDS)
    except requests.RequestException as exc:
        raise JevError(f"Jev could not be reached: {type(exc).__name__}") from None
    if response.status_code != 200:
        raise JevError(f"Jev answered {response.status_code}: {_error_message(response)}")
    return response.json()


def _error_message(response):
    try:
        return response.json()["error"]["message"]
    except (ValueError, KeyError, TypeError):
        return response.text[:200]


def call_jev(state, questions):
    """The whole response from Jev, from the cache when the same question was asked before."""
    body = _request_body(state, questions)
    path = _cache_path(cache_key(body))
    cached = _read_cache(path)
    if cached is not None:
        return cached
    if is_offline():
        raise JevOfflineError(
            f"DEMO_OFFLINE=1 and no saved answer exists in cache/jev for this state and these questions "
            f"({path.name}). Run once with a key to save it.")
    response = _post(body)
    _write_cache(path, body, response)
    return response


def ask_jev(state, questions):
    """Jev's answers, keyed by question name."""
    return call_jev(state, questions)["answers"]


def was_cached(state, questions):
    return _cache_path(cache_key(_request_body(state, questions))).exists()
