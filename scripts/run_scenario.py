"""Play Erik's scenario in the terminal and print the timeline with clock times."""
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import clock, flow  # noqa: E402

LINES = {line["employee_id"]: line["text"]
         for line in json.loads((ROOT / "data" / "demo_script.json").read_text(encoding="utf-8"))["lines"]}


def main():
    f = flow.Flow(clock.Clock(dt.datetime(2026, 12, 12, 8, 10)))
    names = {e: p["first_name"] for e, p in f.employees.items()}
    f.receive_message("E06", LINES["E06"], dt.datetime(2026, 12, 12, 8, 12))
    f.advance_to(dt.datetime(2026, 12, 12, 8, 42))
    f.receive_message("E08", LINES["E08"], dt.datetime(2026, 12, 12, 8, 45))
    f.receive_message("E07", LINES["E07"], dt.datetime(2026, 12, 12, 8, 47))

    print("TIMELINE")
    events = [(m["time"], "CHAT", f"{names.get(m['from'], 'system')} -> {names.get(m['to'], 'all') if m['to'] else 'chat'}: {m['text']}")
              for m in f.chat]
    events += [(e["time"], e["tag"], e["text"] + (f" [p={e['probability']:.2f}]" if e.get("probability") is not None else "")
                + (f" [{', '.join(e['rules'])}]" if e.get("rules") else "")) for e in f.log]
    for time, tag, text in sorted(events, key=lambda x: x[0]):
        print(f"{time:%a %H:%M}  {tag:<8} {text}")
    case = f.cases[0]
    print()
    print(f"Case {case['id']}: {case['status']}. Minutes from message to first question: {f.minutes_to_first_question(case)}.")


if __name__ == "__main__":
    main()
