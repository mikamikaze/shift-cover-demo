# Shift Cover – rules for the agent

This repo is a hackathon prototype. It shows how a sick note in a staff chat leads to a replacement being asked within 30 minutes, with no rule violation ever booked. All data is invented.

## Context

- A fictional cafe chain, Tre Koppar, has three cafes in Stockholm and 15 employees.
- Today a sick note sits unread for hours, and the store manager ends up covering the shift herself.
- The prototype reads the message, finds who may take the shift, ranks them, gives the store manager 30 minutes, and then asks the candidates.
- The measure is minutes from message to first question.
- The demo runs on a projector. Mikael writes in the chat as different people.

## Governing documents

- `PLAN.md` governs the work. One step at a time, in order.
- `data/README.md` describes the test data.

## Working rules

1. Work only on the step in `PLAN.md` that is next.
2. Tick tasks and acceptance criteria in `PLAN.md` with `[x]` once you have seen them met.
3. After every step: commit, report with the template in `PLAN.md`, stop, and wait for "ok".
4. Ask when something is unclear. Write the question under "Open questions" in `PLAN.md`.
5. Do not add dependencies beyond `requirements.txt` without asking.
6. Everything in the repo is in English: code, documentation, interface text, messages and examples.

## What you must never do

- Change `data/answer_key.json`, `data/rule_tests.json` or a test to make it pass.
- Edit a file in `data/` by hand. The data comes from `scripts/generate_data.py`.
- Read `data/answer_key.json` from code under `app/`. Only `tests/` and `scripts/measure_*.py` may.
- Send anything from `data/answer_key.json` to Jev.
- Put `.env` or an API key in git, in logs, in the cache or in a response to the browser.
- Let Jev or a text model decide whether a rule is met. Rules live in `app/rules.py`.
- Book a shift without the rule engine checking it at that moment.
- Edit `app/static/madder-tokens.css`, or use a color, font, size, radius or spacing that is not a token.
- Create or push a public repo without Mikael's yes.

## Architecture

- Code holds the hard rules.
- Jev judges text: what a message is, what someone wishes, whether a reply is a yes.
- The store manager decides. After 30 minutes without an answer, the system may ask the candidates.
- A yes from an employee is an application. The shift is booked only after a new rule check.
- Every product-authored string lives in `app/copy.py`.
- The data model lives in `data/model.json`. The Data Model tab is drawn from it.

## Madder Design System

The whole demo view follows the Madder Design System. The full rules are in `PLAN.md` under "Madder Design System requirements". In short:

- Near-monochrome. The only chromatic color is destructive red, for blocked bookings and errors.
- Square corners. Hairline borders, no shadows, no gradients.
- Hedvig Letters Sans for everything, weights 400 and 500 only. Serif only for one display title.
- Title Case for tabs and actions, sentence case for prose. No emoji and no exclamation marks in product text.
- No logo: the brand name "Madder" in plain type.

## Commands

```
python scripts/generate_data.py          # write data/ and print checksums
python -m pytest -q                      # all tests
DEMO_OFFLINE=1 python -m pytest -q       # without network
python scripts/smoke_call.py             # one call to Jev
DEMO_OFFLINE=1 python -m app.server      # the demo without network
```

## Code style

- Python 3.11 or later. Flask, requests, python-dotenv, pytest.
- Small functions, and no classes where a function will do.
- No code in the flow reads the system clock directly. Use `app/clock.py`.
- One HTML page, one stylesheet of your own, one script. No frameworks and no build chain.
