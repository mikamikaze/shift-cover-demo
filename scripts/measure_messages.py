"""Measurement 1: interpret all ten messages and compare with the answer key. Writes results/messages.md."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import data, interpret  # noqa: E402

KEY = json.loads((ROOT / "data" / "answer_key.json").read_text(encoding="utf-8"))["messages"]
NOT_ABSENCE = ["M03", "M04", "M08", "M10"]
OUT = ROOT / "results" / "messages.md"


def tick(ok):
    return "yes" if ok else "no"


def main():
    schedule = data.load_schedule()
    rows, right_type, right_shift, shifts_in_key, right_urgency = [], 0, 0, 0, 0
    low_absence = []
    for message in data.load_messages():
        result = interpret.interpret(message, schedule)
        expected = KEY[message["id"]]
        type_ok = result["type"] == expected["type"]
        shift_ok = result["shift_id"] == expected["shift_id"]
        urgency_ok = result["urgency"] == expected["urgency"]
        right_type += type_ok
        right_urgency += urgency_ok
        if expected["shift_id"]:
            shifts_in_key += 1
            right_shift += shift_ok
        if message["id"] in NOT_ABSENCE:
            low_absence.append(result["is_absence"] < 0.5)
        rows.append(
            f"| {message['id']} | {result['is_absence']:.2f} | {result['type']} ({result['type_probability']:.2f}) | {expected['type']} | {tick(type_ok)} "
            f"| {result['shift_id'] or '-'} ({result['shift_probability']:.2f}) | {expected['shift_id'] or '-'} | {tick(shift_ok)} "
            f"| {result['urgency']} | {expected['urgency']} | {tick(urgency_ok)} |")
    text = "\n".join([
        "# Measurement 1: message interpretation",
        "",
        "Ten invented chat messages, interpreted by Jev in one call with four questions each, compared with the hand-set answer key.",
        "",
        "| Message | is_absence | type (p) | expected type | right | shift (p) | expected shift | right | urgency | expected urgency | right |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        *rows,
        "",
        "## Summary",
        "",
        f"- Right type: {right_type} of 10 (AC-3.2 needs at least 8).",
        f"- Right shift: {right_shift} of {shifts_in_key} messages that concern a shift (AC-3.3 needs at least 4 of 5).",
        f"- is_absence below 0.5 for M03, M04, M08 and M10: {sum(low_absence)} of 4 (AC-3.4 needs 4).",
        f"- Right urgency: {right_urgency} of 10 (not an acceptance criterion).",
        "",
        "Ten messages are a sanity check, not proof. The sample is too small to tune against or to draw conclusions from.",
        "",
        "## Adjustments to the questions",
        "",
        "- None.",
        "",
    ])
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main()
