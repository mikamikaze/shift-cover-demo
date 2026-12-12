"""Measurement 2: wants_more_hours against the answer key, and the ranking for scenario M05. Writes results/candidates.md."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import data, rank, rules  # noqa: E402

KEY = json.loads((ROOT / "data" / "answer_key.json").read_text(encoding="utf-8"))
OUT = ROOT / "results" / "candidates.md"
SHIFT = KEY["scenario_M05"]["vacant_shift"]


def main():
    schedule = data.load_schedule()
    rules.set_vacant(schedule, SHIFT)
    employees = data.load_employees()

    wish_rows, right, total = [], 0, 0
    for employee_id, person in employees.items():
        expected = KEY["wishes"][employee_id]["wants_more_hours"]
        answers = rank.assess(schedule, SHIFT, employee_id)
        p = answers["wants_more_hours"]
        if expected is None:
            verdict = "no key"
        else:
            total += 1
            ok = (p >= 0.5) == expected
            right += ok
            verdict = "yes" if ok else "no"
        wish_rows.append(f"| {employee_id} {person['first_name']} | {p:.2f} | {answers['fit']:.2f} | "
                         f"{'-' if expected is None else str(expected).lower()} | {verdict} |")

    candidates = rules.candidates(schedule, SHIFT)
    ranked = rank.rank(schedule, SHIFT, candidates)
    expected_order = KEY["scenario_M05"]["expected_order"]
    rank_rows = []
    for row, exp in zip(ranked, expected_order):
        name = employees[row["employee_id"]]["first_name"]
        rank_rows.append(f"| {row['rank']} | {row['employee_id']} {name} | {row['wants_more_hours']:.2f} | {row['fit']:.2f} | "
                         f"{row['score']:.2f} | {row['planned_hours_week']:.1f} | {'yes' if row['last_resort'] else '-'} | "
                         f"{exp['id']} {employees[exp['id']]['first_name']} | {exp['reason']} |")

    text = "\n".join([
        "# Measurement 2: wishes and ranking",
        "",
        f"Jev read each person's wish note with two questions, with the vacant shift `{SHIFT}` as context.",
        "",
        "## wants_more_hours against the answer key",
        "",
        "| Employee | wants_more_hours | fit (0-2) | expected | right side of 0.5 |",
        "| --- | --- | --- | --- | --- |",
        *wish_rows,
        "",
        f"Right side of 0.5 for {right} of {total} employees with an answer in the key (AC-4.3 needs at least 9 of 11).",
        "",
        "## Ranking for scenario M05",
        "",
        f"Candidates who passed the hard rules: {', '.join(candidates)}. Score = 0.6 x wants_more_hours + 0.4 x fit / 2. A store manager on a day off is last (P3).",
        "",
        "| Rank | Candidate | wants_more_hours | fit | score | planned h/week | last resort | expected | expected reason |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        *rank_rows,
        "",
        f"First: {ranked[0]['employee_id']} (AC-4.1 needs E07). Last: {ranked[-1]['employee_id']} (AC-4.2 needs E01).",
        "",
        "Fifteen wish notes are a sanity check, not proof. The sample is too small to tune against or to draw conclusions from.",
        "",
        "## Adjustments to the questions",
        "",
        "- None.",
        "",
    ])
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main()
