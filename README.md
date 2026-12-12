# Shift Cover

A hackathon prototype for a small cafe chain. A sick note in the staff chat leads to the right replacement being asked within 30 minutes, and no booking ever breaks a scheduling rule.

All data is invented.

## What the repo shows

- A chat message is read by Jev, a decision model from Typesafe reached through OpenRouter. Jev answers fixed questions with probabilities: is this an absence, what kind, how urgent, which shift.
- A rule engine in `app/rules.py` checks six scheduling rules in code. Jev never decides whether a rule is met, and no shift is booked without the rule engine checking it at that moment.
- Candidates are ranked from each person's wish note, read by Jev, and from their fit for the shift. The store manager gets a proposal and 30 minutes to act. After that the three best candidates are asked at the same time. The first valid yes wins.
- One page on the Madder Design System with six tabs: Overview, Live Demo, System Log, Flow Comparison, Rules and Data Model. The Overview shows each cafe over the next three days, with shifts filled from the live schedule and a sick risk from Jev: one question per cafe and day, read from the roster's hours that week, days in a row, a late shift before an early one, and the wish notes. The risk is a signal, never a rule. A Start Demo button plays the whole story on its own, at two wall seconds per demo minute on Live Demo and one on System Log. The demo ends with a clear message that Mona has the shift and no other shift needs attention.

## How to run it

Python 3.11 or later.

```
python -m venv .venv
.venv/Scripts/activate        # Windows; on macOS and Linux: source .venv/bin/activate
pip install -r requirements.txt
DEMO_OFFLINE=1 python -m app.server
```

Open http://127.0.0.1:5000. Every Jev answer the demo needs is saved in `cache/jev/`, so the demo runs with no key and no network. The script with the exact lines to type is in [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md).

To ask Jev for real, copy `.env.example` to `.env`, put an OpenRouter key in it and start the server with `DEMO_OFFLINE=0`. New answers are added to the cache.

Tests:

```
python -m pytest -q
```

The tests run offline by default. `DEMO_OFFLINE=0 python -m pytest -q` fills the cache.

## What is measured

Two measurements compare Jev's answers with a hand-set answer key in `data/answer_key.json`. The key is read only by tests and by the measurement scripts, never by the app. The full tables are in `results/`.

Measurement 1, message interpretation ([results/messages.md](results/messages.md)): ten invented chat messages, one Jev call with four questions each.

| Question | Result |
| --- | --- |
| Right type of message | 10 of 10 |
| Right shift, for the five messages about a shift | 5 of 5 |
| is_absence below 0.5 for the four messages that are not absences | 4 of 4 |
| Right urgency | 6 of 10 |

Measurement 2, wishes and ranking ([results/candidates.md](results/candidates.md)): fifteen wish notes, two Jev questions each.

| Question | Result |
| --- | --- |
| wants_more_hours on the right side of 0.5 | 11 of 11 with an answer in the key |
| First in the ranking for the sick note scenario | Mona, as expected. Her note asks for more hours and nothing in it speaks against a Sunday opening, so Jev gives her a high wants-more probability and the top fit level. She has opened at Söder before, so the rule engine lets the booking through |
| Last in the ranking | Karin, the store manager on a day off, as expected |

In the demo scenario the first question goes out 30 minutes after the message, which is the deadline the store manager has.

## Limitations

- All data is invented: the cafes, the people, the schedule, the messages and the wishes.
- The rules are simplified and are not the text of the collective agreement. Six rules, written in code, stand in for it.
- Ten messages and 15 wishes are too few for conclusions. The measurements are a sanity check, not proof.
- The chat is simulated. There is no connection to a real chat tool, and the demo clock runs at one demo minute per wall second, or per two seconds while the Live Demo story plays.
- The sick risk has no sick history to read, only the roster's load and the wish notes, and the Data Model tab does not show it: `data/model.json` is generated and checksummed, and the checksums are tests. A roster the cache has not seen shows a dash offline.

## Layout

| Path | Contents |
| --- | --- |
| `app/` | The Flask server, the rule engine, the Jev client, interpretation, ranking, the flow and the page |
| `data/` | Generated test data, the answer key and the data model. Made by `scripts/generate_data.py` |
| `cache/jev/` | Saved Jev answers, one file per request |
| `results/` | The two measurements |
| `scripts/` | Data generation, the measurements, a smoke call and a terminal run of the scenario |
| `tests/` | Rules, Jev client, interpretation, ranking, flow, server, design system checks and the data model |
| `docs/` | The demo script |

## License

MIT, see [LICENSE](LICENSE).
