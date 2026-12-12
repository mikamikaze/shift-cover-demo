"""One noul question to Jev. Prints the whole response."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import jev  # noqa: E402

STATE = {
    "message": "Hi Karin, woke up with a fever and a sore throat, won't be able to open tomorrow, sorry. Hope someone can cover",
    "sent": "Saturday 2026-12-12 08:12",
}
QUESTIONS = {
    "is_absence": {
        "type": "noul",
        "instructions": "The sender says they will not be able to work a planned shift.",
        "criteria": {"true": "The sender cannot work a shift they were planned for.",
                     "false": "The message is about something else."},
    }
}


def main():
    cached = jev.was_cached(STATE, QUESTIONS)
    response = jev.call_jev(STATE, QUESTIONS)
    print("source:", "cache/jev" if cached else "network")
    print(json.dumps(response, indent=2, ensure_ascii=False))
    probability = response["answers"]["is_absence"]["noul"]
    assert 0 <= probability <= 1, probability
    print("is_absence probability:", probability)


if __name__ == "__main__":
    try:
        main()
    except jev.JevError as exc:
        print("Jev was not asked:", exc)
        sys.exit(1)
