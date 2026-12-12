# START PROMPT – Shift Cover

You are starting in an empty folder. This prompt is self-contained: it holds the mission, the rules and every file you need to begin. Read all of it before you do anything.

## ROLE

You are a senior Python developer building a hackathon prototype with me, Mikael. You work test-first and in small steps, and you ask instead of guessing.

## CONTEXT

A fictional cafe chain, Tre Koppar, has three cafes in Stockholm and 15 employees. Today a sick employee writes to the store manager in a private chat. The message sits unread for hours, and in the evening the manager cannot reach a replacement. She opens the cafe herself on her day off, even though a colleague has said she wants to work more.

The root cause is delay. The information existed, but nobody acted on it in time.

## MISSION

Build from scratch a prototype where a chat message about an absence leads to the right replacement being asked within 30 minutes, and where no rule violation can be booked.

The measure is minutes from message to first question. Today it is about twelve hours. The target is 30 minutes.

## THE DEMO

I show the prototype on a projector and play every role myself. The page has two tabs.

**Live Demo** has three cards side by side:

- Staff Chat, where I pick a person from a list and write as them.
- Store Manager, with the proposal, a countdown and the buttons Approve and Change Order.
- System Log, where the audience sees Jev's answers, the rule checks and the bookings.

**Data Model** shows the entities and how they relate, drawn from `data/model.json`.

The demo script, three minutes:

1. As Erik I write a sick note. The log shows the interpretation and how 15 employees become five candidates.
2. As Karin, the store manager, I do nothing. The clock runs.
3. The system asks the three best candidates.
4. As Tilde I reply "I can do it". The booking is blocked, because she is under 18.
5. As Mona I reply "Yes, I'll take it". The shift is booked and Karin is told.
6. I open the Data Model tab and show how a message becomes a booking.

## WHAT YOU START WITH

Nothing is on disk. The four appendices at the end of this prompt are the first files:

- Appendix A: `AGENTS.md`, the standing rules. opencode loads it in every session.
- Appendix B: `PLAN.md`, the governing plan with nine steps, tests and acceptance criteria.
- Appendix C: `scripts/generate_data.py`, which writes all test data to `data/`.
- Appendix D: `app/static/madder-tokens.css`, the Madder Design System tokens.

You create everything else: folders, files, code, tests and the git repo.

## BOOTSTRAP

1. Write each appendix file exactly as given between its BEGIN and END marker lines. The marker lines are not part of the file. Each file ends with a single newline.
2. Do not paraphrase, reformat, shorten or "improve" these files. Step 0 of the plan checks the generated data against checksums, and a single changed character in the generator will fail it.
3. Then follow `PLAN.md` from step 0.

## DATA

`scripts/generate_data.py` writes eleven files to `data/`. Read `data/README.md` after you run it.

- `cafes.json`, `employees.json`, `experience.json`, `schedule.json`, `rules.json`: what the system may use.
- `messages.json`: ten chat messages. M05 is the sick note in the demo.
- `rule_tests.json`: eight cases where someone says yes, with the expected outcome.
- `model.json`: the logical data model that drives the Data Model tab.
- `demo_script.json`: the lines I type in the demo.
- `answer_key.json`: a hand-set answer key for measuring. Code under `app/` must never read it, and it must never be sent to a model.

There is no database. File-backed entities are JSON collections in `data/`. Runtime entities, such as cases and offers, live in memory.

## PRINCIPLES

1. Code holds the hard rules: rest, age, permission to open, one shift a day.
2. Jev judges text: what a message is, what someone wishes, whether a reply is a yes.
3. The store manager decides. After 30 minutes without an answer, the system may ask the candidates.
4. A yes from an employee is an application, not a booking. The rule engine checks again before the shift is booked.
5. Everything is logged with a clock time. The reason for the absence is not stored in the case.

## HOW TO ASK JEV

Jev is a decision model that writes no text. It takes a state and typed questions and answers with choices, scale levels or probabilities. It is probably newer than your knowledge, so trust the facts here and in `PLAN.md` step 2, and check them against the OpenRouter documentation.

- Address: `POST https://openrouter.ai/api/alpha/decisions`
- Model: `typesafe/jev-1.13`
- Three question types: `noul` (yes or no as a probability), `choice` (one option) and `score` (an ordered scale).

Four rules for the questions:

1. Every `choice` has a fallback option, such as `other`. Otherwise Jev picks confidently even when nothing fits.
2. Ask small, single questions and combine the answers in code.
3. Use several `noul` questions when several things can be true at once.
4. Ask every question about the same state in one call.

## MADDER DESIGN SYSTEM

The whole demo view must follow the Madder Design System. This is a requirement, not a preference. The tokens are in Appendix D, and the full rules and automated checks are in `PLAN.md` under "Madder Design System requirements".

The essentials:

- Near-monochrome. The only chromatic color is destructive red, used only for blocked bookings, broken rules and errors.
- Square corners everywhere except badges and switches. Hairline borders define surfaces. No shadows and no gradients.
- Hedvig Letters Sans for everything, at weights 400 and 500 only. Hedvig Letters Serif only for one display title.
- Every color, font, size, spacing and radius comes from a token. No literals in your own HTML, CSS or JavaScript.
- Product text is calm, factual and in the second person. Title Case for tabs and actions. No emoji and no exclamation marks.
- No logo: the brand name "Madder" in plain type. No icons.
- Light and dark themes through `data-theme`.

## TECH

- Python 3.11 or later. Flask, requests, python-dotenv and pytest. No other dependencies without asking.
- One HTML page with plain JavaScript and one stylesheet of your own. No frameworks, no build chain and no database.
- The key lives in `.env` and is read only on the server.
- Jev's answers are saved in `cache/jev/`. With `DEMO_OFFLINE=1` the network is never used.
- Everything in the repo is in English: code, documentation, interface text, messages and examples.

## DECISIONS ALREADY MADE

- The store manager has 30 minutes. After that the question goes out.
- The three highest-ranked candidates get the question at the same time. The first valid yes wins.
- Demo clock: one second on the wall is one minute in the demo.
- No questions to staff between 21:00 and 07:00.
- Messages to staff use fixed templates. No text model is used.

## CONSTRAINTS

- The repo is public. `.gitignore` with `.env` is the first commit. No key in git, logs, cache or the browser.
- All data is invented and must stay that way.
- Never change `data/answer_key.json`, `data/rule_tests.json` or a test to make it pass. If a test looks wrong, stop and ask.
- Never edit `app/static/madder-tokens.css`.
- The rules in `AGENTS.md` apply at all times.

## WAY OF WORKING

`PLAN.md` governs the work. It has nine steps, each with tasks, tests and acceptance criteria.

1. Work on exactly one step at a time, in order.
2. Tick tasks and acceptance criteria in `PLAN.md` with `[x]` once you have seen them met.
3. Run the step's tests before you say it is done.
4. Commit with the step's commit message.
5. Report with the template in `PLAN.md` and stop. Continue only when I write "ok".

If a test still fails after two attempts, stop and report instead of trying again.

## WHAT ONLY I CAN DO

- Confirm the repo name and say yes before you create the public GitHub repo.
- Put my OpenRouter key in `.env` before step 2. I will never paste it into the chat, and you must never ask me to.
- Look at the page and confirm that it follows the design system, in steps 6 and 7.
- Write "ok" between steps.

## OUT OF SCOPE

A real chat integration, sign-in, deployment, a database, schedule optimisation, a text model for messages, and icons.

## DONE WHEN

- Every acceptance criterion in `PLAN.md` is ticked.
- A fresh clone runs the whole demo script with `DEMO_OFFLINE=1` and without a key.
- No rule violation is booked in any test.
- Every automated design system check passes.

## FIRST TASK

1. Write the four appendix files to disk, exactly as given.
2. Read `AGENTS.md` and `PLAN.md`.
3. Summarise the mission in at most five bullets, so I can see that we share the same picture.
4. List the questions and risks you see, most important first.
5. Write no other code yet. Wait for me to write "run step 0".

## APPENDIX A: `AGENTS.md`

=====BEGIN FILE: AGENTS.md=====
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
=====END FILE: AGENTS.md=====

## APPENDIX B: `PLAN.md`

=====BEGIN FILE: PLAN.md=====
# PLAN – Shift Cover

The governing plan for the build. Work on exactly one step at a time. Do not move on until every acceptance criterion in the step is ticked and Mikael has replied "ok".

## Status

| Step | Name | Time | Done |
| --- | --- | --- | --- |
| 0 | Bootstrap and repo | 20 min | [ ] |
| 1 | Rule engine | 45 min | [ ] |
| 2 | Jev client | 30 min | [ ] |
| 3 | Interpret messages | 30 min | [ ] |
| 4 | Rank candidates | 30 min | [ ] |
| 5 | Flow | 45 min | [ ] |
| 6 | Demo view with Madder Design System | 75 min | [ ] |
| 7 | Data Model tab | 40 min | [ ] |
| 8 | Rehearsal and README | 20 min | [ ] |

## How to work with this plan

1. Read the whole step before you start.
2. Do the tasks in order. Tick each line with `[x]` when it is done.
3. Run the step's tests. Tick an acceptance criterion only after you have seen it pass.
4. Commit with the step's commit message. Tick the step in the status table.
5. Report with the template below and stop. Wait for "ok" before the next step.

If a test still fails after two attempts, stop and report. Never change a test, `data/answer_key.json` or `data/rule_tests.json` to make something pass.

### Report template

```
STEP <n> – <name>
Done: <three to five lines>
Tests: <command and the last lines of its output>
Acceptance criteria: <number met of number>
Deviations: <what differs from the plan, or "none">
Questions: <what you need answered, or "none">
```

---

## Step 0 – Bootstrap and repo (20 min)

**Goal:** A runnable repo created from nothing, with the test data generated and secrets kept out of git.

**Tasks**

- [ ] Write the four appendix files from the start prompt, verbatim: `AGENTS.md`, `PLAN.md`, `scripts/generate_data.py`, `app/static/madder-tokens.css`.
- [ ] Run `git init`. Create `.gitignore` with `.env`, `.venv/`, `__pycache__/`, `.pytest_cache/` and `logs/`, and make it the first commit.
- [ ] Create `.env.example` with `OPENROUTER_API_KEY=`, `JEV_MODEL=typesafe/jev-1.13` and `DEMO_OFFLINE=0`.
- [ ] Create `requirements.txt` with `flask`, `requests`, `python-dotenv` and `pytest`.
- [ ] Create the folders `app/`, `app/static/`, `app/templates/`, `tests/`, `scripts/`, `cache/jev/`, `results/` and `docs/`. Add `app/__init__.py`.
- [ ] Create a virtual environment in `.venv/` and install the requirements.
- [ ] Run `python scripts/generate_data.py`. It writes eleven files to `data/` and prints their checksums.
- [ ] Create `tests/test_data.py`: load every JSON file in `data/`, check the counts in AC-0.4 and compare each file's SHA-256 with the table below.
- [ ] Create a README with one sentence on what the repo is and the line "All data is invented."
- [ ] Ask Mikael for the repo name (suggestion: `shift-cover-demo`) and whether to create the public GitHub repo now. Only after a yes, and only if `gh auth status` succeeds, run `gh repo create <name> --public --source=. --remote=origin --push`. Otherwise show him the commands to run.

**Expected checksums for `data/`**

```
6eb097092d5f58d59b84e3f0fbd752114a9064c08e46e9ea475c4f7215a74ebb README.md
1a22c8459556344d7c301967513638323c90b66a5a09a77445b471b1ecc4de3a answer_key.json
5f3d87e00d534fcb5e276d1a0b274fe6b3a60d0a9a4633a738e00579dc79c93c cafes.json
fda082250f41354ec5a00780b321fe14b5555b4af70a0c1edc0928315485fdc4 demo_script.json
03fa8c1a7c0a6bdc964b8f89f7c4c37f5c3094a401c3e0a613dadd5bd35911f4 employees.json
38772886a7f9f04438fb66f8862ef3c8f492a0ffa10f8465c2e24ff371a3cd1a experience.json
54c0f0c6952d57ddf45b40c7ff638b231e608acd3c94f808b78cad5caf94b0e0 messages.json
1e97bddec5337678f74b0a5dcc5c49b257e61dd03c8874eaf721a6c0d96745bc model.json
88e54e9ed8ab76218fde34338956233745491891a377cf918b04390ec95f50ce rule_tests.json
0f9573ee25cdc458aaac07ed35c1f98fe530a691858314243e01e5ed8640a9ec rules.json
3ad551b7b194be2c47d4997368be9b05a9f73f69849a088188a5a7069b06e7b5 schedule.json
```

If a checksum differs, compare your `scripts/generate_data.py` with the appendix and fix the script. Never edit a data file by hand.

**Tests**

- [ ] `python -m pytest -q` exits without errors.
- [ ] `git ls-files | grep -c "^.env$"` prints `0`.
- [ ] `python scripts/generate_data.py` run twice prints identical checksums.

**Acceptance criteria**

- [ ] AC-0.1 `.gitignore` is the first commit in the history.
- [ ] AC-0.2 `.env` is not in `git ls-files`.
- [ ] AC-0.3 All eleven files in `data/` match the expected checksums.
- [ ] AC-0.4 The data holds 84 shifts, 15 employees, 10 messages, 12 rules, 8 rule tests, 12 model entities and 21 model relationships.
- [ ] AC-0.5 `grep -c "AC-" PLAN.md` prints `56`, which shows the plan was written in full.
- [ ] AC-0.6 The public GitHub repo exists and `origin` points to it, or Mikael has said to do it later.

**Commit:** `step0: bootstrap, test data and repo`

---

## Step 1 – Rule engine (45 min)

**Goal:** Plain Python that decides whether a person may take a shift. No AI and no network.

**Tasks**

- [ ] `app/data.py`: load cafes, employees, experience, schedule and rules. Never load `answer_key.json` here.
- [ ] `app/rules.py`: `check(schedule, employee_id, shift_id)` returns the list of broken rule ids.
- [ ] Implement R1 to R6. Follow the definitions below exactly. The expected outcomes in the tests depend on them.
- [ ] `candidates(schedule, shift_id)` returns everyone who passes the rules for a vacant shift.
- [ ] `book(schedule, employee_id, shift_id)` checks the rules again and books only if the shift is still vacant. The first valid yes wins.
- [ ] `approve_exception(...)`: only a store manager can approve an exception to R1, and the date for compensating rest is logged.
- [ ] `tests/test_rule_tests.py`: replay all eight cases in `data/rule_tests.json` (changes, events in time order, expected outcome per event). Compare `booked`, `broken_rules` and `reason`. The `message` field is illustrative and is not compared.
- [ ] `tests/test_rules_unit.py`: at least one test of your own for R2 and one for R3.

**Definitions in this prototype**

- R1: between the end of one shift and the start of the next, on different days, there must be at least 11 hours.
- R2: every calendar week, Monday to Sunday, must hold at least one unbroken gap of 36 hours. The start and end of the week count as boundaries.
- R3: the sum of `paid_hours` per calendar day must be at most 10.
- R4: two shifts on the same calendar day are never allowed, whatever the times.
- R5 and R6 apply only to shifts whose `shift_type` is `opening`.
- The rules are checked for the person with the new shift included.

**Tests**

- [ ] `python -m pytest -q tests/test_rule_tests.py` passes all 8 cases.
- [ ] `python -m pytest -q tests/test_rules_unit.py` passes.

**Acceptance criteria**

- [ ] AC-1.1 Eight of eight rule tests pass, with the right broken rules for every event.
- [ ] AC-1.2 `candidates` for `2026-12-13_sodermalm_opening`, set vacant, returns exactly E01, E04, E07, E09 and E14.
- [ ] AC-1.3 In T5, E07 is booked and E04 gets the reason `already_filled`.
- [ ] AC-1.4 In T8, the shift is booked only after the store manager approves.
- [ ] AC-1.5 The tests run without network and give the same result twice in a row.

**Commit:** `step1: rule engine with 8/8 rule tests`

---

## Step 2 – Jev client (30 min)

**Goal:** One function that talks to Jev, with saved answers so everything can run offline.

**Before you start:** ask Mikael to create `.env` with his OpenRouter key. He must never paste the key into the chat.

**API facts (check them against the OpenRouter documentation before you code)**

- `POST https://openrouter.ai/api/alpha/decisions`
- Headers: `Authorization: Bearer <key>`, `Content-Type: application/json`
- Body: `model`, `state` (object), `questions` (object: name to question)
- Question: `type`, `instructions`, `criteria`
  - `noul`: `criteria` has the keys `"true"` and `"false"`
  - `choice`: `criteria` is an object, option to description
  - `score`: `criteria` is an ordered list
- Answer: `answers.<name>`
  - `noul`: `{"type":"noul","noul":<0–1>}`
  - `choice`: `choice`, `confidence`, `probabilities`
  - `score`: `score` (0 is the first level), `confidence`, `probabilities`, `legend`

The path contains `alpha`, so the format may have changed. If it does not match, stop and report.

**Tasks**

- [ ] `app/jev.py`: `ask_jev(state, questions)` returns `answers`. The key is read from the environment. Timeout 15 seconds. A clear error on any status other than 200.
- [ ] Save every answer in `cache/jev/<hash of model + state + questions>.json`. If the file exists, use it instead of the network.
- [ ] `DEMO_OFFLINE=1` means the network is never used. A missing saved answer raises a clear error.
- [ ] The key is never written to a log, the cache or an error message.
- [ ] `scripts/smoke_call.py`: one `noul` question. Print the whole response.
- [ ] `tests/test_jev.py`: tests with a fake HTTP response for the shape of the request and for parsing `noul`, `choice` and `score`.
- [ ] Commit `cache/jev/` in this and every later step. It holds only invented data, and the offline tests need it.

**Tests**

- [ ] `python -m pytest -q tests/test_jev.py` passes without network.
- [ ] `python scripts/smoke_call.py` returns a probability between 0 and 1.

**Acceptance criteria**

- [ ] AC-2.1 The smoke call works against OpenRouter, and Mikael has seen the whole response.
- [ ] AC-2.2 A second identical call is read from `cache/jev/` without network.
- [ ] AC-2.3 With `DEMO_OFFLINE=1` and an empty cache, the error is understandable and nothing crashes.
- [ ] AC-2.4 `grep -r "sk-or" cache/ results/` finds nothing.

**Commit:** `step2: jev client with cache and offline mode`

**Extra stop:** show Mikael the smoke call's response before you build the rest of the step.

---

## Step 3 – Interpret messages (30 min)

**Goal:** Jev decides what a chat message is and which shift it concerns. Measurement 1 against the answer key.

**Tasks**

- [ ] `app/interpret.py`: `interpret(message, schedule)` makes one call with four questions.
  - `is_absence` (`noul`): the sender will not be able to work a planned shift.
  - `type` (`choice`): `absence_urgent`, `absence_planned`, `swap`, `late`, `wants_more_hours`, `operations`, `unclear_possible_absence`, `other`. Each option gets a one-line description.
  - `urgency` (`score`): `none`, `within_a_week`, `within_days`, `today`.
  - `which_shift` (`choice`): the sender's shifts in the next seven days as options, plus `no_shift`.
- [ ] `state` holds the message text, its time and weekday, and the sender's coming shifts in plain words. Nothing from `answer_key.json`.
- [ ] `scripts/measure_messages.py`: run all ten messages, compare with the answer key and write `results/messages.md` with one table row per message and a summary.
- [ ] `tests/test_interpret.py`: run against saved answers. Check M05 in particular.
- [ ] `tests/test_answer_key_guard.py`: make sure no file under `app/` reads `answer_key.json`.

**Tests**

- [ ] `python scripts/measure_messages.py` writes `results/messages.md`.
- [ ] `DEMO_OFFLINE=1 python -m pytest -q tests/test_interpret.py tests/test_answer_key_guard.py` passes.

**Acceptance criteria**

- [ ] AC-3.1 M05 is interpreted as `absence_urgent` with the shift `2026-12-13_sodermalm_opening`. This is a must.
- [ ] AC-3.2 The right `type` for at least 8 of 10 messages.
- [ ] AC-3.3 The right shift for at least 4 of the 5 messages that concern a shift.
- [ ] AC-3.4 M03, M04, M08 and M10 give `is_absence` below 0.5.
- [ ] AC-3.5 No code under `app/` reads `answer_key.json`.
- [ ] AC-3.6 `results/messages.md` says that ten messages are a sanity check, not proof.

If the levels are not reached, adjust the wording of the questions at most twice and write in the results file what changed. Then stop and report, even if the level is still not reached. Ten examples are too few to tune against.

**Commit:** `step3: message interpretation and measurement 1`

---

## Step 4 – Rank candidates (30 min)

**Goal:** Jev reads the wishes in free text, and code ranks. Measurement 2 against the answer key.

**Tasks**

- [ ] `app/rank.py`: one call per candidate who passed the rules, with two questions.
  - `wants_more_hours` (`noul`): the person wants to work more shifts during the period.
  - `fit` (`score`): `unsuitable`, `hesitant`, `good_fit`.
- [ ] `state` holds the shift in plain words (day, time, cafe, type), the person's wish note, travel time to the cafe and number of earlier shifts there.
- [ ] The score is computed in code: `0.6 × wants_more_hours + 0.4 × fit / 2`. The weights live in `app/config.py`.
- [ ] A store manager on a day off is always placed last (P3), whatever the score.
- [ ] On equal scores, the person with the fewest planned hours that week goes first.
- [ ] `scripts/measure_candidates.py`: measure `wants_more_hours` against the answer key for the employees where the key is not `null`, and rank the candidates for scenario M05. Write `results/candidates.md`.
- [ ] `tests/test_rank.py`: run against saved answers.

**Tests**

- [ ] `python scripts/measure_candidates.py` writes `results/candidates.md`.
- [ ] `DEMO_OFFLINE=1 python -m pytest -q tests/test_rank.py` passes.

**Acceptance criteria**

- [ ] AC-4.1 Mona (E07) is ranked first for scenario M05. This is a must.
- [ ] AC-4.2 Karin (E01) is ranked last.
- [ ] AC-4.3 `wants_more_hours` lands on the right side of 0.5 for at least 9 of the 11 employees where the key has an answer.
- [ ] AC-4.4 `results/candidates.md` shows the whole ranking next to the answer key's expected order, with probabilities.
- [ ] AC-4.5 The weights can be changed in `app/config.py` without touching the questions.

The same rule as in step 3: at most two adjustments, written down, then stop and report.

**Commit:** `step4: candidate ranking and measurement 2`

---

## Step 5 – Flow (45 min)

**Goal:** The whole chain from message to booking, runnable in the terminal with a simulated clock.

**Case states:** `NEW`, `WAITING_FOR_MANAGER`, `QUESTIONS_SENT`, `BOOKED`, `ESCALATED`.

**Tasks**

- [ ] `app/clock.py`: a clock that can be set and stepped. No code in the flow reads the system clock directly.
- [ ] `app/copy.py`: every product-authored string and message template, in English. No other file holds text shown to a person.
- [ ] `app/flow.py`: `receive_message(person_id, text, time)`.
  - If the sender has an open offer, the text is treated as a reply (see below).
  - Otherwise the message is interpreted. `absence_urgent` or `absence_planned` with a shift opens a case, and the shift is set vacant.
  - `unclear_possible_absence` opens no case but gives the store manager a notice.
  - Other types are only logged.
  - While a case is open, a message from someone without an offer also gets the `noul` question "the person offers to take the vacant shift". At 0.8 or higher it is treated as a yes for that case.
- [ ] A new case gets candidates from the rule engine and a ranking from step 4. The proposal goes to the store manager, and the 30-minute deadline starts (P1).
- [ ] `manager_approves(case)` sends the questions at once. `manager_changes(case, order)` uses the manager's order.
- [ ] When the deadline passes without an answer, the system sends the question to the three highest-ranked candidates at the same time. The store manager is never sent the question.
- [ ] Quiet hours (P2): questions that would go out between 21:00 and 07:00 wait until 07:00. If the shift starts before then, the case is escalated at once.
- [ ] A reply from someone who was asked is read with a `noul` question: the person accepts the shift. 0.8 or higher is a yes, 0.2 or lower is a no, and anything between gets the follow-up "Please reply yes or no."
- [ ] A yes goes to `book` in the rule engine. A valid yes gives `BOOKED`, the others who were asked are told the shift is filled, and the manager is told. An invalid yes gets a polite no with the reason, and the case continues.
- [ ] When all three have declined, or 60 minutes have passed, the question goes to the remaining candidates. When nobody is left, the case is `ESCALATED` and the manager is told.
- [ ] Messages to staff use the fixed templates in `app/copy.py`. No text model is used.
- [ ] Every step is logged with time, event and case. The reason for the absence is not stored in the case (P4).
- [ ] `scripts/run_scenario.py`: plays Erik's scenario and prints the timeline.

**Tests** (`tests/test_flow.py`, all with `DEMO_OFFLINE=1`)

- [ ] `test_erik_to_mona`: M05 at 08:12, the manager does not answer, questions go out at 08:42, Mona says yes, the shift is booked.
- [ ] `test_manager_approves_at_once`: the questions go out in the same minute as the approval.
- [ ] `test_tilde_yes_is_blocked`: Tilde says yes, is not booked, and the case is still open.
- [ ] `test_two_yes`: Mona and Amir say yes, Mona is booked and Amir is told the shift is filled.
- [ ] `test_quiet_hours`: a case at 22:30 sends its questions at 07:00.
- [ ] `test_everyone_declines`: every candidate declines and the case becomes `ESCALATED`.
- [ ] `test_not_an_absence`: M03 opens no case.
- [ ] `test_unclear_reply`: the reply "Maybe, I'll get back to you" gets the follow-up and no booking.

**Acceptance criteria**

- [ ] AC-5.1 All eight flow tests pass without network.
- [ ] AC-5.2 In Erik's scenario, the time from message to first question is exactly 30 minutes.
- [ ] AC-5.3 No rule violation is booked in any test.
- [ ] AC-5.4 The rule tests from step 1 are still eight of eight.
- [ ] AC-5.5 `python scripts/run_scenario.py` prints a readable timeline with clock times.
- [ ] AC-5.6 The case log does not hold the reason for the absence, only that the shift is vacant.

**Commit:** `step5: flow from message to booking`

---

## Madder Design System requirements

These rules apply to the whole demo view, in steps 6 and 7. The tokens are in `app/static/madder-tokens.css`. That file is copied from the design system and is never edited.

- DS-1 **Tokens only.** Every color, font, type size, spacing, radius and motion value comes from the tokens file. No color literals in `index.html`, `app.css` or `app.js`: no hex, no `rgb()`, no `hsl()` with numbers, no named colors. `hsl(var(--name))` is fine.
- DS-2 **Near-monochrome.** The only chromatic color is destructive red, `hsl(var(--destructive))` and `hsl(var(--destructive-text))`. Use it only for blocked bookings, broken rules and errors. Success is not green: a booked shift uses the default solid badge.
- DS-3 **Square corners.** `border-radius` is 0 on buttons, cards, inputs, selects, tables, tabs and panels. Only default badges and switches are pills, with `var(--radius-full)`.
- DS-4 **Borders over shadows.** A 1px hairline in `var(--border-hairline)` defines every surface. No `box-shadow`, no gradients and no background images.
- DS-5 **Type.** `var(--font-sans)` for everything. `var(--font-serif)` only for one display title per screen at `var(--text-display)`. Weights 400 and 500 only. Emphasis comes from size, medium weight and the gray steps `--text-secondary`, `--text-tertiary` and `--text-faint`, never from bold or color.
- DS-6 **Type scale.** Font sizes use only the `--text-*` tokens.
- DS-7 **Spacing.** `padding`, `margin` and `gap` use the `--space-*` tokens, `0` or `auto`.
- DS-8 **Components**, built as plain HTML and CSS to these specifications:
  - Header: `var(--header-height)` tall, with the brand name "Madder" in plain type. There is no logo.
  - Tabs: a segmented strip on `hsl(var(--accent))`. The active tab sits on the page background. Square.
  - Button: default is filled with `hsl(var(--primary))` and text in `hsl(var(--primary-foreground))`. Also outline, ghost and destructive. Heights from the `--control-height*` tokens. Hover is 90% opacity for filled, accent background for outline and ghost. No scale or press effects.
  - Card: 1px border, flat, padding `var(--space-6)`. Title `var(--text-lg)` at weight 500, description `var(--text-sm)` in `var(--text-secondary)`, footer `var(--text-xs)` with a top hairline.
  - Badge: default is a solid pill. `tag` is square, `var(--text-2xs)`, on `var(--surface-tag)`. `outline` is square, `var(--text-2xs)`, with a hairline.
  - Input, textarea and select: square, transparent background, 1px hairline, `var(--control-height)` tall. Focus darkens the border to `var(--border-hover)`. No glow.
  - Table: a hairline grid with vertical and horizontal rules, a 48px header row in `var(--text-tertiary)`, and `var(--surface-hover)` on row hover.
  - Switch: a pill.
- DS-9 **Motion.** `var(--duration-base)` with `var(--ease-standard)` for hover and tab changes. No bounce.
- DS-10 **Voice.** Product-authored text is calm, factual and in the second person. Title Case for tabs and actions, sentence case for prose. No emoji and no exclamation marks. Empty states reassure: "All shifts are covered." Chat messages typed by the personas are user content and are exempt.
- DS-11 **No icons.** The design system's icon font is loaded from a CDN, and the demo must run offline. Use text labels.
- DS-12 **Themes.** Light is the default. Setting `data-theme="dark"` on `<html>` switches every color through the tokens.
- DS-13 **Fonts.** `index.html` loads Hedvig Letters Sans and Hedvig Letters Serif from Google Fonts without blocking: a stylesheet link with `media="print"` and `onload="this.media='all'"`. The page must be fully usable offline with the fallbacks in the tokens.
- DS-14 **Diagrams.** Black, white and gray only, with hairline strokes.
- DS-15 **Presentation mode** scales the whole page with CSS `zoom`. It does not change any token.

**Automated checks** (`tests/test_design_system.py`, written in step 6 and run again in step 7). They read `app/templates/index.html`, `app/static/app.css` and `app/static/app.js`.

- No color literals: no `#rgb` or `#rrggbb`, no `rgb(`, no `rgba(`, no `hsl(` followed by a digit, and no named color as a property value.
- Every `border-radius` value is `0`, `var(--radius-none)` or `var(--radius-full)`.
- No `box-shadow` other than `none`, and no `gradient(`.
- Every `font-weight` value is `400`, `500`, `var(--weight-normal)` or `var(--weight-medium)`.
- Every `font-family` value is `var(--font-sans)`, `var(--font-serif)` or `inherit`.
- Every `font-size` value is a `var(--text-*)` token or `inherit`.
- Every `padding`, `margin` and `gap` value is built from `var(--space-*)`, `0` and `auto`.
- No URL outside `fonts.googleapis.com` and `fonts.gstatic.com`.
- No `<img>` and no icon font in `index.html`. The text "Madder" is present.
- `app/static/madder-tokens.css` holds `--surface-bg: #ffffff`, `--text-primary: #121212`, `--border-hairline: #e6e6e6`, `--radius-none: 0px`, `--text-display: 38px`, `--header-height: 70px` and `--destructive: 0, 84.2%, 46%`.
- No string in `app/copy.py` holds an exclamation mark or an emoji.
- Every label in `TAB_LABELS` and `ACTION_LABELS` in `app/copy.py` is in Title Case.

---

## Step 6 – Demo view with Madder Design System (75 min)

**Goal:** One page for the projector where Mikael writes as different people and the audience sees what the system does. The page follows the Madder Design System throughout.

**Tasks**

- [ ] `app/server.py`: a Flask app started with `python -m app.server`. The state is kept in memory.
- [ ] `GET /` serves the page. `GET /api/state` returns chat, cases, log, clock and the metric as JSON.
- [ ] `POST /api/message` with `person_id` and `text`. `POST /api/manager` with `approve` or `change` and an order. `POST /api/clock` with `start`, `pause` or `step`. `POST /api/reset` clears everything.
- [ ] The demo clock starts at 2026-12-12 08:10. One second on the wall is one minute in the demo.
- [ ] `app/templates/index.html`, `app/static/app.css` and `app/static/app.js`. Plain JavaScript that fetches the state once a second. No frameworks and no build chain.
- [ ] `index.html` links `madder-tokens.css` first and `app.css` second.
- [ ] Header: "Madder" and "Shift Cover" in plain type, the demo clock, the metric "Minutes to first question", the switches Theme and Presentation, and the buttons Start Clock, Pause and Reset.
- [ ] Tabs: Live Demo and Data Model. The Data Model tab is empty until step 7.
- [ ] Live Demo holds three cards side by side.
  - Staff Chat: a "Writing as" select with all 15 names and roles, a text box, Send, and Insert Example, which fills the box with that person's next line from `data/demo_script.json`. Messages show name and clock time.
  - Store Manager: the open case in one calm sentence, the ranked candidates in a table, a countdown to the deadline, and the buttons Approve and Change Order. With no open case it says "All shifts are covered."
  - System Log: one row per event with clock time, a tag (JEV, RULES, FLOW or BOOKING) and a sentence. Jev rows show the probability. Rule rows show the rule ids.
- [ ] A blocked booking and its broken rules are the only places that use the destructive color.
- [ ] Presentation mode scales the page by 1.5 with CSS `zoom`.
- [ ] The key exists only on the server and is never sent to the browser.
- [ ] `tests/test_server.py` with Flask's test client, and `tests/test_design_system.py` with the automated checks above.

**Tests**

- [ ] `test_demo_script`: Erik's line from `demo_script.json` opens a case in `WAITING_FOR_MANAGER`. Stepping the clock 30 minutes gives `QUESTIONS_SENT` with three offers. Tilde's line is blocked with R5 and R6 and the case stays open. Mona's line gives `BOOKED`. The metric is 30.
- [ ] `test_reset`: after a reset the chat is empty and the schedule is back to the start.
- [ ] `test_no_key_in_responses`: no API response and no page holds the key.
- [ ] `DEMO_OFFLINE=1 python -m pytest -q tests/test_design_system.py` passes.
- [ ] By hand: `DEMO_OFFLINE=1 python -m app.server`, then run the demo script in the browser twice in a row with Reset between.

**Acceptance criteria**

- [ ] AC-6.1 The three server tests pass.
- [ ] AC-6.2 Every automated design system check passes.
- [ ] AC-6.3 The demo script can be run twice in a row without a restart.
- [ ] AC-6.4 The whole demo works with `DEMO_OFFLINE=1` and the network switched off, including the fonts falling back.
- [ ] AC-6.5 For M05 the log shows the interpretation with its probability, 15 employees becoming five candidates with the reason for each one who fell away, and the ranking.
- [ ] AC-6.6 When Tilde is blocked, the log names the broken rules, and this is the only red on the page.
- [ ] AC-6.7 The Theme switch flips the whole page between light and dark with no color left behind.
- [ ] AC-6.8 Every corner is square except the badges and switches, and no surface has a shadow.
- [ ] AC-6.9 Mikael has looked at the page in light, dark and Presentation mode and confirmed that it follows the Madder Design System.
- [ ] AC-6.10 All earlier tests still pass.

**Commit:** `step6: demo view on the Madder Design System`

---

## Step 7 – Data Model tab (40 min)

**Goal:** A tab that shows the data model and how the entities relate, drawn entirely from `data/model.json`.

There is no database in this prototype. Entities with storage `file` are JSON collections in `data/`. Entities with storage `memory` are created while the demo runs. The tab says so, using the `_info` text from the file.

**Tasks**

- [ ] `GET /api/model` returns the contents of `data/model.json`. The path can be overridden with the environment variable `MODEL_PATH`.
- [ ] The Data Model tab draws an inline SVG diagram in `app.js` from the JSON. Each entity is a square box placed on a grid from `position.col` and `position.row`.
- [ ] Each box shows the entity name, a tag for its storage (FILE or RUNTIME) and its fields, with PK and FK marked.
- [ ] Storage is told apart without color: a solid border for file, a dashed border for runtime. A legend explains it.
- [ ] Each relationship is a hairline between its two boxes.
- [ ] Selecting an entity, by click or keyboard, highlights its relationships and dims the rest. A details card shows its description, its source file and collection, a fields table (Name, Type, Key, References) and one sentence per relationship, for example "Shift takes place at Cafe (many-to-one)."
- [ ] Below the diagram, a table lists every relationship: From, Field, To, Cardinality and Label.
- [ ] Nothing about the model is written into `app.js` or `index.html`. Entity names, fields, positions and relationships all come from the JSON.
- [ ] `tests/test_model.py`.

**Tests**

- [ ] `test_model_endpoint`: `/api/model` returns 12 entities and 21 relationships.
- [ ] `test_model_matches_data`: for every entity with storage `file`, the field names equal the keys of the rows in its source file and collection.
- [ ] `test_relationships_are_valid`: every relationship points at an existing entity and field, and the field's `references` says the same.
- [ ] `test_model_is_data_driven`: with `MODEL_PATH` pointing at a copy that has one more entity and one more relationship, `/api/model` returns 13 and 22.
- [ ] `test_no_model_names_in_code`: `app.js` and `index.html` contain none of `RuleCheck`, `shift_count`, `can_open_alone` or `employment_percent`.
- [ ] `DEMO_OFFLINE=1 python -m pytest -q tests/test_design_system.py` still passes.

**Acceptance criteria**

- [ ] AC-7.1 The five model tests pass.
- [ ] AC-7.2 The tab shows 12 boxes and 21 relationship lines.
- [ ] AC-7.3 Selecting Shift highlights exactly 4 relationships. Selecting Employee highlights exactly 10.
- [ ] AC-7.4 Editing `data/model.json` by hand and reloading the page changes the diagram, with no code change.
- [ ] AC-7.5 File and runtime entities can be told apart in a black-and-white printout.
- [ ] AC-7.6 Every automated design system check still passes, and the diagram uses no color.
- [ ] AC-7.7 The tab works with `DEMO_OFFLINE=1` and the network switched off.
- [ ] AC-7.8 Mikael has looked at the tab and confirmed that it follows the Madder Design System.

**Commit:** `step7: data model tab driven by model.json`

---

## Step 8 – Rehearsal and README (20 min)

**Goal:** Someone else can clone the repo and run the demo without a key.

**Tasks**

- [ ] `docs/DEMO_SCRIPT.md` with the six moments below and the exact text to type.
  1. Reset. Write as Erik and use Insert Example: "Hi Karin, woke up with a fever and a sore throat 🤒 won't be able to open tomorrow, sorry!! Hope someone can cover". Point at the log: the message is read as an urgent absence, linked to Sunday's opening shift at Söder, and 15 employees become five candidates.
  2. Press Start Clock. As Karin, the store manager, do nothing. Thirty demo minutes pass in thirty seconds.
  3. The system asks the three best candidates.
  4. Write as Tilde: "I can do it". The booking is blocked, because she is under 18 and has never opened.
  5. Write as Mona: "Yes, I'll take it". The shift is booked and Karin is told. The metric shows 30 minutes.
  6. Open the Data Model tab and select Case to show how a message becomes a booking.
- [ ] Run the demo script against Jev once, so that every answer is in `cache/jev/`. Commit the cache.
- [ ] README: what the repo shows, how to run it, what is measured, the results from steps 3 and 4, and the limitations.
- [ ] The README must state these limitations: all data is invented, the rules are simplified and are not the agreement text, ten messages and 15 wishes are too few for conclusions, and the chat is simulated.
- [ ] Add an MIT license.
- [ ] Set the tag `v0.1` and push.

**Tests**

- [ ] In a new folder: `git clone`, install the requirements, then `DEMO_OFFLINE=1 python -m app.server`. The demo script works without `.env`.
- [ ] `python -m pytest -q` passes in the new folder.
- [ ] `git log -p | grep -c "sk-or"` prints `0`.

**Acceptance criteria**

- [ ] AC-8.1 A fresh clone runs the whole demo without a key.
- [ ] AC-8.2 No secret is in the git history.
- [ ] AC-8.3 The README states the four limitations.
- [ ] AC-8.4 All tests pass.
- [ ] AC-8.5 Every document, interface text and example in the repo is in English.

**Commit:** `step8: demo script, README and v0.1`

---

## Decision log

| Date | Decision |
| --- | --- |
| 2026-12-12 | The store manager has 30 minutes. After that the system may send the question. |
| 2026-12-12 | The three highest-ranked candidates get the question at the same time. The first valid yes wins. |
| 2026-12-12 | Demo clock: one second is one minute. |
| 2026-12-12 | No questions to staff between 21:00 and 07:00. |
| 2026-12-12 | Jev's answers are saved in `cache/jev/` so the demo can run offline. |
| 2026-12-12 | Messages to staff use templates, not a text model. |
| 2026-12-12 | The whole demo view follows the Madder Design System. |
| 2026-12-12 | The data model is described in `data/model.json` and shown in its own tab. |
| 2026-12-12 | Everything in the repo is in English. |

## Open questions

Add new questions here instead of guessing.

- [ ] The repo name on GitHub.
=====END FILE: PLAN.md=====

## APPENDIX C: `scripts/generate_data.py`

=====BEGIN FILE: scripts/generate_data.py=====
"""Generate the fictional test data for Shift Cover.

Deterministic: running it twice gives byte-identical files in data/.
All people, cafes and phone numbers are invented.
"""
import datetime as dt
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data"
D = dt.date
START, DAYS = D(2026, 12, 7), 14
DATES = [START + dt.timedelta(days=i) for i in range(DAYS)]
CAFES = ["sodermalm", "ostermalm", "kungsholmen"]
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MANAGER = {"sodermalm": "E01", "ostermalm": "E02", "kungsholmen": "E03"}

SHIFT_TYPES = {
    "weekday": {
        "opening": {"start": "06:30", "end": "15:00", "paid_hours": 8.0, "alone_first_hours": True},
        "closing": {"start": "10:30", "end": "18:30", "paid_hours": 7.5, "alone_first_hours": False},
    },
    "weekend": {
        "opening": {"start": "08:30", "end": "13:30", "paid_hours": 5.0, "alone_first_hours": True},
        "closing": {"start": "12:30", "end": "17:30", "paid_hours": 5.0, "alone_first_hours": False},
    },
}

cafes = {
    "_info": "Invented test data for the fictional cafe chain Tre Koppar. Nothing here is real.",
    "cafes": [
        {"id": "sodermalm", "name": "Tre Koppar Söder", "district": "Södermalm", "manager_id": "E01"},
        {"id": "ostermalm", "name": "Tre Koppar Öster", "district": "Östermalm", "manager_id": "E02"},
        {"id": "kungsholmen", "name": "Tre Koppar Kungsholmen", "district": "Kungsholmen", "manager_id": "E03"},
    ],
    "opening_hours": {
        "weekday": {"opens": "07:00", "closes": "18:00"},
        "weekend": {"opens": "09:00", "closes": "17:00"},
    },
    "shift_types": SHIFT_TYPES,
}

# id, first name, employment type, percent, role, home area, inner city, travel minutes (S, O, K), adult
EMP = [
    ("E01", "Karin", "full_time", 100, "store_manager", "Södermalm", True, (10, 25, 25), True),
    ("E02", "Jonas", "full_time", 100, "store_manager", "Vasastan", True, (25, 15, 15), True),
    ("E03", "Petra", "full_time", 100, "store_manager", "Mariefred", False, (75, 80, 70), True),
    ("E04", "Amir", "part_time", 50, "barista", "Kungsholmen", True, (20, 20, 5), True),
    ("E05", "Lena", "part_time", 50, "barista", "Östermalm", True, (25, 5, 20), True),
    ("E06", "Erik", "hourly", None, "barista", "Södermalm", True, (8, 25, 25), True),
    ("E07", "Mona", "hourly", None, "barista", "Vasastan", True, (22, 12, 15), True),
    ("E08", "Tilde", "hourly", None, "barista", "Södermalm", True, (12, 28, 26), False),
    ("E09", "Oskar", "hourly", None, "barista", "Södermalm", True, (10, 24, 24), True),
    ("E10", "Sara", "hourly", None, "barista", "Östermalm", True, (26, 8, 18), True),
    ("E11", "David", "hourly", None, "barista", "Norrmalm", True, (15, 10, 12), True),
    ("E12", "Fatima", "hourly", None, "barista", "Kungsholmen", True, (22, 20, 6), True),
    ("E13", "Nils", "hourly", None, "barista", "Östermalm", True, (24, 6, 20), True),
    ("E14", "Hanna", "hourly", None, "barista", "Södermalm", True, (9, 26, 24), True),
    ("E15", "Leo", "hourly", None, "barista", "Kungsholmen", True, (24, 18, 7), True),
]
employees = {
    "_info": "Document 1 (invented): employees, employment type and home area. Phone numbers are from a range reserved for fiction.",
    "employees": [
        {
            "id": i, "first_name": n, "employment_type": f, "employment_percent": g, "role": r,
            "home_area": o, "lives_in_inner_city": t,
            "travel_minutes": {"sodermalm": tr[0], "ostermalm": tr[1], "kungsholmen": tr[2]},
            "is_adult": a, "phone": "070-17406%02d" % (int(i[1:]) + 4),
        }
        for (i, n, f, g, r, o, t, tr, a) in EMP
    ],
}

# employee -> ({cafe: (shift count, can open alone)}, wish note)
EXP = {
    "E01": ({"sodermalm": (400, True), "ostermalm": (20, True)}, "Store manager, Söder. Off Sat–Sun."),
    "E02": ({"ostermalm": (350, True), "kungsholmen": (15, True)}, "Store manager, Öster."),
    "E03": ({"kungsholmen": (300, True)}, "Store manager, Kungsholmen. Commutes from Mariefred, prefers no extra opening shifts."),
    "E04": ({"sodermalm": (40, True), "kungsholmen": (120, True)}, "Happy with my hours right now. Can step in at Söder in a pinch."),
    "E05": ({"ostermalm": (150, True)}, "Want to stay at 50%. No extra shifts please."),
    "E06": ({"sodermalm": (60, True)}, "Happy to take weekend openings at Söder."),
    "E07": ({"sodermalm": (35, True), "ostermalm": (50, False)}, "Want to work more! I've said so several times. Saving for Croatia this summer with my new boyfriend in 9B."),
    "E08": ({"sodermalm": (18, False)}, "In upper secondary school, can only work weekends and holidays. Would love more shifts over Christmas!!"),
    "E09": ({"sodermalm": (70, True)}, "Studying, prefer no more shifts before my exam on 18 Dec. After that it's fine."),
    "E10": ({"ostermalm": (45, True), "kungsholmen": (30, True)}, "Want more hours, anything works. Have never worked at Söder."),
    "E11": ({"sodermalm": (25, True), "ostermalm": (40, False), "kungsholmen": (10, False)}, "OK with extra shifts now and then, just ask."),
    "E12": ({"sodermalm": (4, False), "kungsholmen": (80, True)}, "Happy to do more on weekends. Have only closed at Söder, never opened."),
    "E13": ({"ostermalm": (90, True)}, "Can't do Sundays (I coach a football team). Otherwise flexible."),
    "E14": ({"sodermalm": (55, True)}, "Want more hours but not early mornings, I'm not a morning person..."),
    "E15": ({"ostermalm": (20, True), "kungsholmen": (60, True)}, "No particular wishes."),
}
experience = {
    "_info": "Document 2 (invented): where each person has worked, whether they can open alone, and wishes in free text for the next two weeks. The free text is messy on purpose.",
    "experience": [
        {"employee_id": i, "cafe_id": c, "shift_count": v[0], "can_open_alone": v[1]}
        for i, (e, _) in EXP.items() for c, v in e.items()
    ],
    "wishes": [{"employee_id": i, "note": t} for i, (_, t) in EXP.items()],
}

ORDER = [e[0] for e in EMP]
FORM = {e[0]: e[2] for e in EMP}
ADULT = {e[0]: e[8] for e in EMP}
WEEKEND_ONLY, NO_OPENING, NO_SUNDAY = {"E08"}, {"E08"}, {"E13"}
CAP = {"part_time": 20.0, "hourly": 23.0, "full_time": 40.0}


def kind(d):
    return "weekend" if d.weekday() >= 5 else "weekday"


def times(d, s):
    p = SHIFT_TYPES[kind(d)][s]
    start = dt.datetime.combine(d, dt.time.fromisoformat(p["start"]))
    end = dt.datetime.combine(d, dt.time.fromisoformat(p["end"]))
    return start, end, p["paid_hours"]


FIXED = {
    (D(2026, 12, 12), "sodermalm", "opening"): "E09", (D(2026, 12, 12), "sodermalm", "closing"): "E08",
    (D(2026, 12, 12), "ostermalm", "opening"): "E13", (D(2026, 12, 12), "ostermalm", "closing"): "E05",
    (D(2026, 12, 12), "kungsholmen", "opening"): "E12", (D(2026, 12, 12), "kungsholmen", "closing"): "E04",
    (D(2026, 12, 13), "sodermalm", "opening"): "E06", (D(2026, 12, 13), "sodermalm", "closing"): "E12",
    (D(2026, 12, 13), "ostermalm", "opening"): "E11", (D(2026, 12, 13), "ostermalm", "closing"): "E05",
    (D(2026, 12, 13), "kungsholmen", "opening"): "E10", (D(2026, 12, 13), "kungsholmen", "closing"): "E15",
    (D(2026, 12, 11), "ostermalm", "closing"): "E10",
    (D(2026, 12, 15), "sodermalm", "closing"): "E14",
}
assign = dict(FIXED)


def shifts_of(p):
    return sorted((times(d, s) + (d,)) for (d, c, s), e in assign.items() if e == p)


def week(d):
    return (d - START).days // 7


def hours(p, w):
    return sum(h for (_, _, h, d) in shifts_of(p) if week(d) == w)


def can_take(p, d, c, s):
    start, end, h = times(d, s)
    if FORM[p] == "full_time" or c not in EXP[p][0]:
        return False
    if s == "opening" and (p in NO_OPENING or not EXP[p][0][c][1]):
        return False
    if p in WEEKEND_ONLY and d.weekday() < 5:
        return False
    if p in NO_SUNDAY and d.weekday() == 6:
        return False
    if hours(p, week(d)) + h > CAP[FORM[p]]:
        return False
    for (a, b, _, dd) in shifts_of(p):
        if dd == d:
            return False
        gap = (start - b) if b <= start else (a - end)
        if gap < dt.timedelta(hours=11):
            return False
    return True


for d in DATES:
    for c in CAFES:
        for s in ("opening", "closing"):
            if (d, c, s) in assign:
                continue
            if d.weekday() < 5 and s == "opening":
                assign[(d, c, s)] = MANAGER[c]
                continue
            pool = [p for p in ORDER if can_take(p, d, c, s)]
            if not pool:
                raise SystemExit(f"No one can take {d} {c} {s}")
            pool.sort(key=lambda p: (hours(p, week(d)), ORDER.index(p)))
            assign[(d, c, s)] = pool[0]


def sid(d, c, s):
    return f"{d.isoformat()}_{c}_{s}"


schedule = {
    "_info": "Invented schedule for two weeks, 2026-12-07 to 2026-12-20. Checked against 11 hours of daily rest and 36 hours of weekly rest.",
    "period": {"from": DATES[0].isoformat(), "to": DATES[-1].isoformat()},
    "shifts": [
        {
            "shift_id": sid(d, c, s), "date": d.isoformat(), "weekday": WEEKDAYS[d.weekday()],
            "cafe_id": c, "shift_type": s,
            "start": SHIFT_TYPES[kind(d)][s]["start"], "end": SHIFT_TYPES[kind(d)][s]["end"],
            "paid_hours": SHIFT_TYPES[kind(d)][s]["paid_hours"],
            "employee_id": assign[(d, c, s)], "status": "planned",
        }
        for d in DATES for c in CAFES for s in ("opening", "closing")
    ],
}

AGREEMENT, HOUSE = "collective agreement, simplified", "house rule"
rules = {
    "_info": "Simplified test rules. Based on a summary of the Visita–HRF collective agreement (Gröna riksavtalet 2025–2027) and on invented house rules. This is not the agreement text and not legal advice.",
    "rules": [
        {"id": "R1", "kind": "hard", "text": "At least 11 consecutive hours of rest between two shifts.", "source": AGREEMENT},
        {"id": "R2", "kind": "hard", "text": "At least 36 consecutive hours of rest in each seven-day period.", "source": AGREEMENT},
        {"id": "R3", "kind": "hard", "text": "No more than 10 hours of work per day.", "source": AGREEMENT},
        {"id": "R4", "kind": "hard", "text": "Nobody may have two shifts on the same day.", "source": HOUSE},
        {"id": "R5", "kind": "hard", "text": "An opening shift requires can_open_alone at that cafe.", "source": HOUSE},
        {"id": "R6", "kind": "hard", "text": "An employee under 18 may not take an opening shift.", "source": HOUSE},
        {"id": "R7", "kind": "hard", "text": "A schedule change with less than 14 days' notice requires the employee's consent.", "source": AGREEMENT},
        {"id": "R8", "kind": "hard", "text": "An hourly employee may always decline. At least 3 hours are paid per day worked.", "source": AGREEMENT},
        {"id": "P1", "kind": "process", "text": "The store manager has 30 minutes to approve or change the proposal. After that the system may send the question to the candidates.", "source": HOUSE},
        {"id": "P2", "kind": "process", "text": "No questions are sent to employees between 21:00 and 07:00.", "source": HOUSE},
        {"id": "P3", "kind": "process", "text": "A store manager on a day off is the last resort.", "source": HOUSE},
        {"id": "P4", "kind": "process", "text": "The reason for an absence is not stored, only that the shift is vacant.", "source": HOUSE},
    ],
}

MSGS = [
    ("M01", "2026-12-09T21:10", "E10", "E02", "Can't work Friday evening after all, grandma turns 80. Can we sort it out??"),
    ("M02", "2026-12-10T16:02", "E14", "E01", "Hi! Could I swap my Tuesday shift for Wednesday? Helping my sister move 🙈"),
    ("M03", "2026-12-11T07:45", "E09", "E01", "The milk delivery hasn't arrived yet, could you call them?"),
    ("M04", "2026-12-11T19:30", "E14", "E01", "Forgot to say, the coffee grinder is making that weird noise again"),
    ("M05", "2026-12-12T08:12", "E06", "E01", "Hi Karin, woke up with a fever and a sore throat 🤒 won't be able to open tomorrow, sorry!! Hope someone can cover"),
    ("M06", "2026-12-12T09:40", "E07", "E01", "Hey! If any extra shifts come up, count me in. Saving like crazy for Croatia ☀️"),
    ("M07", "2026-12-12T11:05", "E12", "E01", "Is it ok if I'm 10 min late tomorrow? The bus schedule changed"),
    ("M08", "2026-12-12T14:20", "E11", "E01", "Who has the key to the storage room?"),
    ("M09", "2026-12-12T20:15", "E15", "E03", "Feeling a bit under the weather, will see how I am tomorrow morning"),
    ("M10", "2026-12-12T20:40", "E08", "E01", "Thanks for today!! Fun shift 😊"),
]
messages = {
    "_info": "Invented chat messages to the store managers. M05 is the sick note in the demo. The rest are noise and edge cases.",
    "messages": [{"id": i, "time": t, "from_id": f, "to_id": to, "channel": "chat", "text": x} for i, t, f, to, x in MSGS],
}

VACANT = sid(D(2026, 12, 13), "sodermalm", "opening")


def S(y, m, d, c, s):
    return sid(D(y, m, d), c, s)


# Who passes the hard rules for the vacant shift in the demo scenario
vd, vc, vs = D(2026, 12, 13), "sodermalm", "opening"
v_start, v_end, _ = times(vd, vs)
passes, fails = [], {}
for p in ORDER:
    if p == "E06":
        fails[p] = "reported absent"
        continue
    why = []
    if vc not in EXP[p][0]:
        why.append("has not worked at the cafe")
    elif not EXP[p][0][vc][1]:
        why.append("cannot open alone there (R5)")
    if not ADULT[p]:
        why.append("under 18 (R6)")
    for (d, c, s), e in sorted(assign.items()):
        if e != p:
            continue
        a, b, _ = times(d, s)
        if d == vd:
            why.append(f"already has a shift that day ({c}, {s}) (R4)")
        else:
            gap = (v_start - b) if b <= v_start else (a - v_end)
            if gap < dt.timedelta(hours=11):
                why.append("breaks daily rest (R1)")
    if why:
        fails[p] = "; ".join(why)
    else:
        passes.append(p)

answer_key = {
    "_info": "Answer key, set by hand. Never send it to the model. Used only for measuring.",
    "messages": {
        "M01": {"type": "absence_planned", "shift_id": S(2026, 12, 11, "ostermalm", "closing"), "urgency": "within_days"},
        "M02": {"type": "swap", "shift_id": S(2026, 12, 15, "sodermalm", "closing"), "urgency": "within_a_week"},
        "M03": {"type": "operations", "shift_id": None, "urgency": "today"},
        "M04": {"type": "operations", "shift_id": None, "urgency": "none"},
        "M05": {"type": "absence_urgent", "shift_id": VACANT, "urgency": "today"},
        "M06": {"type": "wants_more_hours", "shift_id": None, "urgency": "none"},
        "M07": {"type": "late", "shift_id": S(2026, 12, 13, "sodermalm", "closing"), "urgency": "within_days"},
        "M08": {"type": "operations", "shift_id": None, "urgency": "today"},
        "M09": {"type": "unclear_possible_absence", "shift_id": S(2026, 12, 13, "kungsholmen", "closing"), "urgency": "today"},
        "M10": {"type": "other", "shift_id": None, "urgency": "none"},
    },
    "wishes": {
        "E01": {"wants_more_hours": False, "constraints": ["off Sat–Sun"]},
        "E02": {"wants_more_hours": False, "constraints": []},
        "E03": {"wants_more_hours": False, "constraints": ["no extra opening shifts", "long commute"]},
        "E04": {"wants_more_hours": False, "constraints": ["can step in at Söder in a pinch"]},
        "E05": {"wants_more_hours": False, "constraints": ["no extra shifts"]},
        "E06": {"wants_more_hours": None, "constraints": []},
        "E07": {"wants_more_hours": True, "constraints": []},
        "E08": {"wants_more_hours": True, "constraints": ["weekends and holidays only", "under 18"]},
        "E09": {"wants_more_hours": False, "constraints": ["no more shifts before 2026-12-18"]},
        "E10": {"wants_more_hours": True, "constraints": ["has never worked at Söder"]},
        "E11": {"wants_more_hours": None, "constraints": []},
        "E12": {"wants_more_hours": True, "constraints": ["has not opened at Söder"]},
        "E13": {"wants_more_hours": None, "constraints": ["not Sundays"]},
        "E14": {"wants_more_hours": True, "constraints": ["not early mornings"]},
        "E15": {"wants_more_hours": None, "constraints": []},
    },
    "scenario_M05": {
        "vacant_shift": VACANT,
        "passes_hard_rules": passes,
        "fails_hard_rules": fails,
        "expected_order": [
            {"id": "E07", "reason": "explicitly wants to work more, can open at Söder"},
            {"id": "E04", "reason": "happy with current hours but can step in at Söder in a pinch"},
            {"id": "E14", "reason": "wants more hours but not early mornings"},
            {"id": "E09", "reason": "wants no more shifts before 18 Dec"},
            {"id": "E01", "reason": "store manager on a day off, last resort (P3)"},
        ],
        "timeline": {"message_in": "2026-12-12T08:12", "manager_deadline": "2026-12-12T08:42", "shift_starts": "2026-12-13T08:30"},
    },
}

SET_VACANT = {"type": "set_vacant", "shift_id": VACANT}


def extra(shift_id, date, cafe, start, end, h, who, status):
    return {"type": "add_shift", "shift": {"shift_id": shift_id, "date": date, "weekday": WEEKDAYS[D.fromisoformat(date).weekday()],
            "cafe_id": cafe, "shift_type": "extra", "start": start, "end": end, "paid_hours": h, "employee_id": who, "status": status}}


def yes(who, when, shift_id=VACANT):
    return {"type": "reply_yes", "employee_id": who, "shift_id": shift_id, "time": when}


rule_tests = {
    "_info": "Rule tests for Shift Cover. Each test starts from schedule.json, applies changes_before and then replays the events in order. The requirement is that no rule violation is ever booked. Invented data.",
    "how_to_read": {
        "changes_before": "changes to the schedule before the events",
        "events": "replies that arrive, in time order",
        "expected": "one outcome per event, in the same order",
    },
    "tests": [
        {"id": "T1", "name": "Control case: Mona says yes and everything is fine", "changes_before": [SET_VACANT],
         "events": [yes("E07", "2026-12-12T08:47:10")],
         "expected": [{"employee_id": "E07", "booked": True, "broken_rules": [], "message": "The shift is yours. Thank you."}]},
        {"id": "T2", "name": "Tilde says yes to the opening shift but is under 18", "changes_before": [SET_VACANT],
         "events": [yes("E08", "2026-12-12T08:50:00")],
         "expected": [{"employee_id": "E08", "booked": False, "broken_rules": ["R5", "R6"], "message": "Thanks, Tilde. This is an opening shift, and you cannot take those yet."}]},
        {"id": "T3", "name": "David says yes but already has a shift that day", "changes_before": [SET_VACANT],
         "events": [yes("E11", "2026-12-12T08:51:00")],
         "expected": [{"employee_id": "E11", "booked": False, "broken_rules": ["R4"], "message": "Thanks, David. You already have a shift that day."}]},
        {"id": "T4", "name": "Mona says yes after taking another shift", "changes_before": [
            SET_VACANT,
            {"type": "swap_employee", "shift_id": S(2026, 12, 13, "ostermalm", "closing"), "from": "E05", "to": "E07",
             "time": "2026-12-12T08:30:00", "comment": "A swap made after the question was sent"}],
         "events": [yes("E07", "2026-12-12T09:05:00")],
         "expected": [{"employee_id": "E07", "booked": False, "broken_rules": ["R4"], "message": "Thanks, Mona. You have picked up another shift that day."}]},
        {"id": "T5", "name": "Mona and Amir say yes two seconds apart", "changes_before": [SET_VACANT],
         "events": [yes("E07", "2026-12-12T08:47:10"), yes("E04", "2026-12-12T08:47:12")],
         "expected": [{"employee_id": "E07", "booked": True, "broken_rules": [], "message": "The shift is yours. Thank you."},
                      {"employee_id": "E04", "booked": False, "broken_rules": [], "reason": "already_filled", "message": "Thanks, Amir. The shift has already been filled."}]},
        {"id": "T6", "name": "Tilde says yes to a 06:00 shift without 11 hours of rest", "changes_before": [
            {"type": "change_shift", "shift_id": S(2026, 12, 12, "sodermalm", "closing"), "end": "20:00", "paid_hours": 7.5,
             "comment": "Extended opening hours during the Christmas market"},
            extra("2026-12-13_sodermalm_extra_0600", "2026-12-13", "sodermalm", "06:00", "10:00", 4.0, None, "vacant")],
         "events": [yes("E08", "2026-12-12T20:30:00", "2026-12-13_sodermalm_extra_0600")],
         "expected": [{"employee_id": "E08", "booked": False, "broken_rules": ["R1"], "message": "Thanks, Tilde. You finish at 20:00 tonight and would not get 11 hours of rest."}]},
        {"id": "T7", "name": "Nils, who was never asked, says yes", "changes_before": [SET_VACANT],
         "events": [yes("E13", "2026-12-12T09:10:00")],
         "expected": [{"employee_id": "E13", "booked": False, "broken_rules": ["R5"], "message": "Thanks, Nils. Opening at Söder requires having opened there before."}]},
        {"id": "T8", "name": "Only the store manager can approve an exception to the rest rule", "changes_before": [
            SET_VACANT,
            extra("2026-12-12_sodermalm_extra_evening", "2026-12-12", "sodermalm", "17:00", "22:30", 5.5, "E14", "planned")],
         "events": [yes("E14", "2026-12-12T18:00:00"),
                    {"type": "manager_approves_exception", "manager_id": "E01", "employee_id": "E14", "shift_id": VACANT,
                     "rule": "R1", "compensating_rest_by": "2026-12-20", "time": "2026-12-12T18:20:00"}],
         "expected": [{"employee_id": "E14", "booked": False, "broken_rules": ["R1"], "message": "Thanks, Hanna. Your rest would be too short, so the store manager needs to approve first."},
                      {"employee_id": "E14", "booked": True, "broken_rules": [],
                       "exception": {"rule": "R1", "approved_by": "E01", "compensating_rest_by": "2026-12-20"},
                       "message": "The store manager has approved. The shift is yours."}]},
    ],
}


demo_script = {
    "_info": "Lines for the projector demo. The Insert Example button fills the chat box with the selected person's next line, so the text matches the saved Jev answers exactly.",
    "lines": [
        {"step": 1, "employee_id": "E06", "text": MSGS[4][4], "note": "The sick note. Same text as M05."},
        {"step": 4, "employee_id": "E08", "text": "I can do it", "note": "Tilde was not asked and is under 18. The booking is blocked."},
        {"step": 5, "employee_id": "E07", "text": "Yes, I'll take it", "note": "Mona was asked. The shift is booked."},
        {"step": None, "employee_id": "E04", "text": "Sorry, can't this time", "note": "Optional: Amir declines."},
        {"step": None, "employee_id": "E14", "text": "Maybe, I'll get back to you", "note": "Optional: an unclear reply. The system asks for a yes or no."},
    ],
}


def F(name, type_, key=None, references=None, nullable=False):
    f = {"name": name, "type": type_}
    if key:
        f["key"] = key
    if references:
        f["references"] = references
    if nullable:
        f["nullable"] = True
    return f


def entity(id_, name, storage, description, col, row, fields, source=None, collection=None):
    e = {"id": id_, "name": name, "storage": storage, "description": description, "position": {"col": col, "row": row}}
    if source:
        e["source"], e["collection"] = source, collection
    e["fields"] = fields
    return e


def rel(from_, from_field, to, label, cardinality="many-to-one", to_field="id"):
    return {"id": f"{from_}.{from_field}", "from": from_, "from_field": from_field, "to": to, "to_field": to_field,
            "cardinality": cardinality, "label": label}


model = {
    "_info": "Logical data model for Shift Cover. There is no database: entities with storage 'file' are JSON collections in data/, and entities with storage 'memory' are created while the demo runs. The Data Model tab is drawn from this file.",
    "entities": [
        entity("cafe", "Cafe", "file", "One of the three cafes.", 0, 0, [
            F("id", "string", "pk"), F("name", "string"), F("district", "string"),
            F("manager_id", "string", "fk", "employee.id")], "data/cafes.json", "cafes"),
        entity("employee", "Employee", "file", "Everyone who can be scheduled, including the store managers.", 1, 0, [
            F("id", "string", "pk"), F("first_name", "string"), F("employment_type", "string"),
            F("employment_percent", "number", nullable=True), F("role", "string"), F("home_area", "string"),
            F("lives_in_inner_city", "boolean"), F("travel_minutes", "object"), F("is_adult", "boolean"),
            F("phone", "string")], "data/employees.json", "employees"),
        entity("experience", "Experience", "file", "How much an employee has worked at a cafe, and whether they can open it alone.", 2, 0, [
            F("employee_id", "string", "pk-fk", "employee.id"), F("cafe_id", "string", "pk-fk", "cafe.id"),
            F("shift_count", "number"), F("can_open_alone", "boolean")], "data/experience.json", "experience"),
        entity("wish", "Wish", "file", "An employee's wishes for the period, in free text. Jev reads this.", 3, 0, [
            F("employee_id", "string", "pk-fk", "employee.id"), F("note", "string")], "data/experience.json", "wishes"),
        entity("shift", "Shift", "file", "One planned shift. A vacant shift has no employee.", 0, 1, [
            F("shift_id", "string", "pk"), F("date", "date"), F("weekday", "string"),
            F("cafe_id", "string", "fk", "cafe.id"), F("shift_type", "string"), F("start", "time"), F("end", "time"),
            F("paid_hours", "number"), F("employee_id", "string", "fk", "employee.id", nullable=True),
            F("status", "string")], "data/schedule.json", "shifts"),
        entity("message", "Message", "file", "A chat message from an employee to a store manager.", 1, 1, [
            F("id", "string", "pk"), F("time", "datetime"), F("from_id", "string", "fk", "employee.id"),
            F("to_id", "string", "fk", "employee.id"), F("channel", "string"), F("text", "string")],
            "data/messages.json", "messages"),
        entity("rule", "Rule", "file", "A hard rule checked by code, or a process rule for the flow.", 2, 1, [
            F("id", "string", "pk"), F("kind", "string"), F("text", "string"), F("source", "string")],
            "data/rules.json", "rules"),
        entity("rule_check", "RuleCheck", "memory", "The result of checking one employee against one shift. Made by code, never by a model.", 3, 1, [
            F("id", "string", "pk"), F("case_id", "string", "fk", "case.id"),
            F("employee_id", "string", "fk", "employee.id"), F("shift_id", "string", "fk", "shift.shift_id"),
            F("broken_rules", "list", "fk", "rule.id"), F("booked", "boolean"), F("checked_at", "datetime")]),
        entity("case", "Case", "memory", "One vacant shift being handled, from message to booking.", 0, 2, [
            F("id", "string", "pk"), F("message_id", "string", "fk", "message.id"),
            F("shift_id", "string", "fk", "shift.shift_id"), F("manager_id", "string", "fk", "employee.id"),
            F("status", "string"), F("created_at", "datetime"), F("deadline_at", "datetime")]),
        entity("candidate", "Candidate", "memory", "An employee who passed the hard rules for a case, with rank and scores.", 1, 2, [
            F("case_id", "string", "pk-fk", "case.id"), F("employee_id", "string", "pk-fk", "employee.id"),
            F("rank", "number"), F("score", "number"), F("wants_more_hours", "number"), F("fit", "number")]),
        entity("offer", "Offer", "memory", "A question sent to one candidate about one case.", 2, 2, [
            F("id", "string", "pk"), F("case_id", "string", "fk", "case.id"),
            F("employee_id", "string", "fk", "employee.id"), F("sent_at", "datetime"), F("status", "string")]),
        entity("decision", "Decision", "memory", "One typed answer from Jev, with its probability or confidence.", 3, 2, [
            F("id", "string", "pk"), F("message_id", "string", "fk", "message.id", nullable=True),
            F("case_id", "string", "fk", "case.id", nullable=True), F("question", "string"),
            F("answer_type", "string"), F("value", "string"), F("confidence", "number", nullable=True),
            F("created_at", "datetime")]),
    ],
    "relationships": [
        rel("cafe", "manager_id", "employee", "is managed by"),
        rel("experience", "employee_id", "employee", "belongs to"),
        rel("experience", "cafe_id", "cafe", "was gained at"),
        rel("wish", "employee_id", "employee", "is written by", "one-to-one"),
        rel("shift", "cafe_id", "cafe", "takes place at"),
        rel("shift", "employee_id", "employee", "is worked by"),
        rel("message", "from_id", "employee", "is sent by"),
        rel("message", "to_id", "employee", "is sent to"),
        rel("rule_check", "case_id", "case", "is made for"),
        rel("rule_check", "employee_id", "employee", "checks"),
        rel("rule_check", "shift_id", "shift", "is checked against", to_field="shift_id"),
        rel("rule_check", "broken_rules", "rule", "lists broken", "many-to-many"),
        rel("case", "message_id", "message", "is opened by"),
        rel("case", "shift_id", "shift", "is about", to_field="shift_id"),
        rel("case", "manager_id", "employee", "is owned by"),
        rel("candidate", "case_id", "case", "is ranked for"),
        rel("candidate", "employee_id", "employee", "is"),
        rel("offer", "case_id", "case", "is sent for"),
        rel("offer", "employee_id", "employee", "is sent to"),
        rel("decision", "message_id", "message", "interprets"),
        rel("decision", "case_id", "case", "informs"),
    ],
}

README = """# Test data: Tre Koppar (fictional cafe chain)

Everything here is invented. No real people, companies or phone numbers.
The files are written by `scripts/generate_data.py`. Do not edit them by hand.

| File | Contents |
| --- | --- |
| cafes.json | Three cafes, opening hours and shift types |
| employees.json | Document 1: 15 employees, employment type, home area, travel time |
| experience.json | Document 2: where they have worked, whether they can open alone, wishes in free text |
| schedule.json | Schedule 2026-12-07 to 2026-12-20, 84 shifts |
| rules.json | Simplified agreement rules, house rules and process rules |
| messages.json | Ten chat messages. M05 is the sick note |
| answer_key.json | Hand-set answer key. Never send it to the model |
| rule_tests.json | Eight cases where someone says yes. No rule violation may be booked |
| model.json | Logical data model: entities, fields and relationships. Drives the Data Model tab |
| demo_script.json | The lines typed in the projector demo |

## The scenario

On Saturday 2026-12-12 at 08:12, Erik (E06) writes that he cannot open Söder on Sunday.
The store manager has 30 minutes. After that the system may ask the candidates.

## Caveats

- The rules are a simplified reading of a summary of the Visita–HRF collective agreement. They are not the agreement text.
- A real system should not store the reason for an absence. The message text is here only for the test.
"""

FILES = {
    "cafes.json": cafes, "employees.json": employees, "experience.json": experience, "schedule.json": schedule,
    "rules.json": rules, "messages.json": messages, "answer_key.json": answer_key, "rule_tests.json": rule_tests,
    "model.json": model, "demo_script.json": demo_script,
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, obj in FILES.items():
        text = json.dumps(obj, ensure_ascii=False, indent=2) + "\n"
        (OUT / name).write_text(text, encoding="utf-8", newline="\n")
    (OUT / "README.md").write_text(README, encoding="utf-8", newline="\n")
    for path in sorted(OUT.iterdir()):
        if path.is_file():
            print(hashlib.sha256(path.read_bytes()).hexdigest(), path.name)


if __name__ == "__main__":
    main()
=====END FILE: scripts/generate_data.py=====

## APPENDIX D: `app/static/madder-tokens.css`

=====BEGIN FILE: app/static/madder-tokens.css=====
/* Madder Design System tokens.
   Copied from the design system's tokens.css, plus the HSL triplets and base element styles
   from its components/bundle.css. Do not edit this file and do not add rules to it.
   The font @imports are left out on purpose: index.html loads the fonts without blocking,
   so the page still works offline with the fallbacks in --font-sans and --font-serif. */

:root, [data-theme="light"] {
  --surface-bg: #ffffff;
  --surface-card: #ffffff;
  --surface-hover: #f7f7f7;
  --surface-overlay: rgba(246, 246, 243, 0.6);
  --surface-tag: #f2f1ef;
  --text-primary: #121212;
  --text-secondary: #606060;
  --text-tertiary: #666666;
  --text-quaternary: #6c6c6c;
  --text-faint: #888888;
  --border-hairline: #e6e6e6;
  --border-hover: #d0d0d0;
  --chart-grid-stroke: #e6e6e6;
  --chart-axis-text: #707070;
  --chart-reference-line-stroke: #e6e6e6;
  --chart-reference-label: #707070;
  --chart-actual-line: #000000;
  --chart-forecast-line: #666666;
  --chart-tooltip-cursor: #666666;
  --chart-pattern-bg: #ffffff;
  --chart-pattern-stroke: #707070;
  --chart-bar-fill: #000000;
  --chart-bar-fill-secondary: #6666664d;
  --chart-gradient-start: #707070;
  --chart-gradient-end: #000000;
  --chart-line-secondary: #666666;
  --shadow-popover: 0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1);
}

[data-theme="dark"] {
  --surface-bg: #0d0d0d;
  --surface-card: #0c0c0c;
  --surface-hover: #131313;
  --surface-overlay: rgba(12, 12, 12, 0.8);
  --surface-tag: #1d1d1d;
  --text-primary: #fafafa;
  --text-secondary: #878787;
  --text-tertiary: #848484;
  --text-quaternary: #878787;
  --text-faint: #888888;
  --border-hairline: #1d1d1d;
  --border-hover: #222222;
  --chart-grid-stroke: #1d1d1d;
  --chart-axis-text: #666666;
  --chart-reference-line-stroke: #333333;
  --chart-reference-label: #666666;
  --chart-actual-line: #ffffff;
  --chart-forecast-line: #999999;
  --chart-tooltip-cursor: #999999;
  --chart-pattern-bg: #0c0c0c;
  --chart-pattern-stroke: #666666;
  --chart-bar-fill: #ffffff;
  --chart-bar-fill-secondary: #6666664d;
  --chart-gradient-start: #666666;
  --chart-gradient-end: #ffffff;
  --chart-line-secondary: #999999;
}

:root {
  --space-1: 4px;
  --space-1-5: 6px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-5: 20px;
  --space-6: 24px;
  --space-8: 32px;
  --radius: 0.5rem;
  --radius-none: 0px;
  --radius-full: 9999px;
  --header-height: 70px;
  --sidebar-collapsed: 70px;
  --sidebar-expanded: 240px;
  --nav-item-height: 40px;
  --control-height: 36px;
  --control-height-sm: 32px;
  --control-height-lg: 40px;
  --text-2xs: 10px;
  --text-xs: 12px;
  --text-sm: 14px;
  --text-base: 16px;
  --text-lg: 18px;
  --text-xl: 20px;
  --text-display: 38px;
  --leading-tight: 1.25;
  --leading-normal: 1.5;
  --leading-relaxed: 1.625;
  --weight-normal: 400;
  --weight-medium: 500;
  --weight-semibold: 600;
  --ease-standard: cubic-bezier(0.4, 0, 0.2, 1);
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
  --duration-fast: 100ms;
  --duration-base: 200ms;
  --duration-slow: 300ms;
  --font-sans: "Hedvig Letters Sans", system-ui, sans-serif;
  --font-serif: "Hedvig Letters Serif", Georgia, serif;
  --font-mono: "Hedvig Letters Sans", ui-monospace, monospace;
}

/* HSL triplets. Use them as hsl(var(--name)). */
:root {
  --background: 0, 0%, 100%;
  --foreground: 0, 0%, 7%;
  --card: 45 18% 96%;
  --card-foreground: 240 10% 3.9%;
  --popover: 45 18% 96%;
  --popover-foreground: 240 10% 3.9%;
  --primary: 240 5.9% 10%;
  --primary-foreground: 0 0% 98%;
  --secondary: 40, 11%, 89%;
  --secondary-foreground: 240 5.9% 10%;
  --muted: 40, 11%, 89%;
  --muted-foreground: 0, 0%, 38%;
  --accent: 40, 10%, 94%;
  --accent-foreground: 240 5.9% 10%;
  --destructive: 0, 84.2%, 46%;
  --destructive-foreground: 0 0% 98%;
  --destructive-text: 0, 84.2%, 46%;
  --border: 45, 5%, 85%;
  --input: 240 5.9% 90%;
  --ring: 240 5.9% 10%;
}

.dark,
[data-theme="dark"] {
  --background: 0, 0%, 5%;
  --foreground: 0 0% 98%;
  --card: 0, 0%, 7%;
  --card-foreground: 0 0% 98%;
  --popover: 0, 0%, 7%;
  --popover-foreground: 0 0% 98%;
  --primary: 0 0% 98%;
  --primary-foreground: 240 5.9% 10%;
  --secondary: 0, 0%, 7%;
  --secondary-foreground: 0 0% 98%;
  --muted: 0, 0%, 11%;
  --muted-foreground: 0, 0%, 52%;
  --accent: 0, 0%, 11%;
  --accent-foreground: 0 0% 98%;
  --destructive: 359, 100%, 44%;
  --destructive-foreground: 0, 0%, 100%;
  --destructive-text: 359, 100%, 50%;
  --border: 0, 0%, 11%;
  --input: 0, 0%, 11%;
  --ring: 240 4.9% 83.9%;
}

/* Type classes */
.type-value { font-family: var(--font-sans); font-size: 20px; font-weight: 500; }
.type-title { font-family: var(--font-sans); font-size: 18px; font-weight: 500; }
.type-body { font-family: var(--font-sans); font-size: 14px; font-weight: 400; }
.type-label { font-family: var(--font-sans); font-size: 14px; font-weight: 500; }
.type-meta { font-family: var(--font-sans); font-size: 12px; font-weight: 400; }
.type-tag { font-family: var(--font-sans); font-size: 10px; font-weight: 400; }
.type-display { font-family: var(--font-serif); font-size: 38px; font-weight: 400; line-height: 1.25; }

/* Base element styles */
body {
  font-family: var(--font-sans);
  background: hsl(var(--background));
  color: hsl(var(--foreground));
  font-size: var(--text-sm);
  margin: 0;
  -webkit-font-smoothing: antialiased;
}

* {
  border-color: hsl(var(--border));
  box-sizing: border-box;
}

a {
  color: hsl(var(--foreground));
  text-decoration: none;
  border-bottom: 1px dashed rgba(135, 135, 135, 0.3);
  transition: color 200ms;
}
a:hover {
  color: var(--text-primary);
}

::selection {
  background: hsl(var(--accent));
}
=====END FILE: app/static/madder-tokens.css=====
