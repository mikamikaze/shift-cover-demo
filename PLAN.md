# PLAN – Shift Cover

The governing plan for the build. Work on exactly one step at a time. Do not move on until every acceptance criterion in the step is ticked and Mikael has replied "ok".

## Status

| Step | Name | Time | Done |
| --- | --- | --- | --- |
| 0 | Bootstrap and repo | 20 min | [x] |
| 1 | Rule engine | 45 min | [x] |
| 2 | Jev client | 30 min | [x] |
| 3 | Interpret messages | 30 min | [x] |
| 4 | Rank candidates | 30 min | [x] |
| 5 | Flow | 45 min | [x] |
| 6 | Demo view with Madder Design System | 75 min | [x] |
| 7 | Data Model tab | 40 min | [x] |
| 8 | Rehearsal and README | 20 min | [x] |
| 9 | Scripted demo, flow comparison and rules tab | 60 min | [x] |
| 10 | Demo pace, log demo, why Mona and a clear ending | 60 min | [x] |
| 11 | Overview tab with filled shifts and sick risk | 60 min | [x] |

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

- [x] Write the four appendix files from the start prompt, verbatim: `AGENTS.md`, `PLAN.md`, `scripts/generate_data.py`, `app/static/madder-tokens.css`.
- [x] Run `git init`. Create `.gitignore` with `.env`, `.venv/`, `__pycache__/`, `.pytest_cache/` and `logs/`, and make it the first commit.
- [x] Create `.env.example` with `OPENROUTER_API_KEY=`, `JEV_MODEL=typesafe/jev-1.13` and `DEMO_OFFLINE=0`.
- [x] Create `requirements.txt` with `flask`, `requests`, `python-dotenv` and `pytest`.
- [x] Create the folders `app/`, `app/static/`, `app/templates/`, `tests/`, `scripts/`, `cache/jev/`, `results/` and `docs/`. Add `app/__init__.py`.
- [x] Create a virtual environment in `.venv/` and install the requirements.
- [x] Run `python scripts/generate_data.py`. It writes eleven files to `data/` and prints their checksums.
- [x] Create `tests/test_data.py`: load every JSON file in `data/`, check the counts in AC-0.4 and compare each file's SHA-256 with the table below.
- [x] Create a README with one sentence on what the repo is and the line "All data is invented."
- [x] Ask Mikael for the repo name (suggestion: `shift-cover-demo`) and whether to create the public GitHub repo now. Only after a yes, and only if `gh auth status` succeeds, run `gh repo create <name> --public --source=. --remote=origin --push`. Otherwise show him the commands to run.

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

- [x] `python -m pytest -q` exits without errors.
- [x] `git ls-files | grep -c "^.env$"` prints `0`.
- [x] `python scripts/generate_data.py` run twice prints identical checksums.

**Acceptance criteria**

- [x] AC-0.1 `.gitignore` is the first commit in the history.
- [x] AC-0.2 `.env` is not in `git ls-files`.
- [x] AC-0.3 All eleven files in `data/` match the expected checksums.
- [x] AC-0.4 The data holds 84 shifts, 15 employees, 10 messages, 12 rules, 8 rule tests, 12 model entities and 21 model relationships.
- [x] AC-0.5 `grep -c "AC-" PLAN.md` prints `56`, which shows the plan was written in full.
- [x] AC-0.6 The public GitHub repo exists and `origin` points to it, or Mikael has said to do it later.

**Commit:** `step0: bootstrap, test data and repo`

---

## Step 1 – Rule engine (45 min)

**Goal:** Plain Python that decides whether a person may take a shift. No AI and no network.

**Tasks**

- [x] `app/data.py`: load cafes, employees, experience, schedule and rules. Never load `answer_key.json` here.
- [x] `app/rules.py`: `check(schedule, employee_id, shift_id)` returns the list of broken rule ids.
- [x] Implement R1 to R6. Follow the definitions below exactly. The expected outcomes in the tests depend on them.
- [x] `candidates(schedule, shift_id)` returns everyone who passes the rules for a vacant shift.
- [x] `book(schedule, employee_id, shift_id)` checks the rules again and books only if the shift is still vacant. The first valid yes wins.
- [x] `approve_exception(...)`: only a store manager can approve an exception to R1, and the date for compensating rest is logged.
- [x] `tests/test_rule_tests.py`: replay all eight cases in `data/rule_tests.json` (changes, events in time order, expected outcome per event). Compare `booked`, `broken_rules` and `reason`. The `message` field is illustrative and is not compared.
- [x] `tests/test_rules_unit.py`: at least one test of your own for R2 and one for R3.

**Definitions in this prototype**

- R1: between the end of one shift and the start of the next, on different days, there must be at least 11 hours.
- R2: every calendar week, Monday to Sunday, must hold at least one unbroken gap of 36 hours. The start and end of the week count as boundaries.
- R3: the sum of `paid_hours` per calendar day must be at most 10.
- R4: two shifts on the same calendar day are never allowed, whatever the times.
- R5 and R6 apply only to shifts whose `shift_type` is `opening`.
- The rules are checked for the person with the new shift included.

**Tests**

- [x] `python -m pytest -q tests/test_rule_tests.py` passes all 8 cases.
- [x] `python -m pytest -q tests/test_rules_unit.py` passes.

**Acceptance criteria**

- [x] AC-1.1 Eight of eight rule tests pass, with the right broken rules for every event.
- [x] AC-1.2 `candidates` for `2026-12-13_sodermalm_opening`, set vacant, returns exactly E01, E04, E07, E09 and E14.
- [x] AC-1.3 In T5, E07 is booked and E04 gets the reason `already_filled`.
- [x] AC-1.4 In T8, the shift is booked only after the store manager approves.
- [x] AC-1.5 The tests run without network and give the same result twice in a row.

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

- [x] `app/jev.py`: `ask_jev(state, questions)` returns `answers`. The key is read from the environment. Timeout 15 seconds. A clear error on any status other than 200.
- [x] Save every answer in `cache/jev/<hash of model + state + questions>.json`. If the file exists, use it instead of the network.
- [x] `DEMO_OFFLINE=1` means the network is never used. A missing saved answer raises a clear error.
- [x] The key is never written to a log, the cache or an error message.
- [x] `scripts/smoke_call.py`: one `noul` question. Print the whole response.
- [x] `tests/test_jev.py`: tests with a fake HTTP response for the shape of the request and for parsing `noul`, `choice` and `score`.
- [x] Commit `cache/jev/` in this and every later step. It holds only invented data, and the offline tests need it.

**Tests**

- [x] `python -m pytest -q tests/test_jev.py` passes without network.
- [x] `python scripts/smoke_call.py` returns a probability between 0 and 1.

**Acceptance criteria**

- [x] AC-2.1 The smoke call works against OpenRouter, and Mikael has seen the whole response.
- [x] AC-2.2 A second identical call is read from `cache/jev/` without network.
- [x] AC-2.3 With `DEMO_OFFLINE=1` and an empty cache, the error is understandable and nothing crashes.
- [x] AC-2.4 `grep -r "sk-or" cache/ results/` finds nothing.

**Commit:** `step2: jev client with cache and offline mode`

**Extra stop:** show Mikael the smoke call's response before you build the rest of the step.

---

## Step 3 – Interpret messages (30 min)

**Goal:** Jev decides what a chat message is and which shift it concerns. Measurement 1 against the answer key.

**Tasks**

- [x] `app/interpret.py`: `interpret(message, schedule)` makes one call with four questions.
  - `is_absence` (`noul`): the sender will not be able to work a planned shift.
  - `type` (`choice`): `absence_urgent`, `absence_planned`, `swap`, `late`, `wants_more_hours`, `operations`, `unclear_possible_absence`, `other`. Each option gets a one-line description.
  - `urgency` (`score`): `none`, `within_a_week`, `within_days`, `today`.
  - `which_shift` (`choice`): the sender's shifts in the next seven days as options, plus `no_shift`.
- [x] `state` holds the message text, its time and weekday, and the sender's coming shifts in plain words. Nothing from `answer_key.json`.
- [x] `scripts/measure_messages.py`: run all ten messages, compare with the answer key and write `results/messages.md` with one table row per message and a summary.
- [x] `tests/test_interpret.py`: run against saved answers. Check M05 in particular.
- [x] `tests/test_answer_key_guard.py`: make sure no file under `app/` reads `answer_key.json`.

**Tests**

- [x] `python scripts/measure_messages.py` writes `results/messages.md`.
- [x] `DEMO_OFFLINE=1 python -m pytest -q tests/test_interpret.py tests/test_answer_key_guard.py` passes.

**Acceptance criteria**

- [x] AC-3.1 M05 is interpreted as `absence_urgent` with the shift `2026-12-13_sodermalm_opening`. This is a must.
- [x] AC-3.2 The right `type` for at least 8 of 10 messages.
- [x] AC-3.3 The right shift for at least 4 of the 5 messages that concern a shift.
- [x] AC-3.4 M03, M04, M08 and M10 give `is_absence` below 0.5.
- [x] AC-3.5 No code under `app/` reads `answer_key.json`.
- [x] AC-3.6 `results/messages.md` says that ten messages are a sanity check, not proof.

If the levels are not reached, adjust the wording of the questions at most twice and write in the results file what changed. Then stop and report, even if the level is still not reached. Ten examples are too few to tune against.

**Commit:** `step3: message interpretation and measurement 1`

---

## Step 4 – Rank candidates (30 min)

**Goal:** Jev reads the wishes in free text, and code ranks. Measurement 2 against the answer key.

**Tasks**

- [x] `app/rank.py`: one call per candidate who passed the rules, with two questions.
  - `wants_more_hours` (`noul`): the person wants to work more shifts during the period.
  - `fit` (`score`): `unsuitable`, `hesitant`, `good_fit`.
- [x] `state` holds the shift in plain words (day, time, cafe, type), the person's wish note, travel time to the cafe and number of earlier shifts there.
- [x] The score is computed in code: `0.6 × wants_more_hours + 0.4 × fit / 2`. The weights live in `app/config.py`.
- [x] A store manager on a day off is always placed last (P3), whatever the score.
- [x] On equal scores, the person with the fewest planned hours that week goes first.
- [x] `scripts/measure_candidates.py`: measure `wants_more_hours` against the answer key for the employees where the key is not `null`, and rank the candidates for scenario M05. Write `results/candidates.md`.
- [x] `tests/test_rank.py`: run against saved answers.

**Tests**

- [x] `python scripts/measure_candidates.py` writes `results/candidates.md`.
- [x] `DEMO_OFFLINE=1 python -m pytest -q tests/test_rank.py` passes.

**Acceptance criteria**

- [x] AC-4.1 Mona (E07) is ranked first for scenario M05. This is a must.
- [x] AC-4.2 Karin (E01) is ranked last.
- [x] AC-4.3 `wants_more_hours` lands on the right side of 0.5 for at least 9 of the 11 employees where the key has an answer.
- [x] AC-4.4 `results/candidates.md` shows the whole ranking next to the answer key's expected order, with probabilities.
- [x] AC-4.5 The weights can be changed in `app/config.py` without touching the questions.

The same rule as in step 3: at most two adjustments, written down, then stop and report.

**Commit:** `step4: candidate ranking and measurement 2`

---

## Step 5 – Flow (45 min)

**Goal:** The whole chain from message to booking, runnable in the terminal with a simulated clock.

**Case states:** `NEW`, `WAITING_FOR_MANAGER`, `QUESTIONS_SENT`, `BOOKED`, `ESCALATED`.

**Tasks**

- [x] `app/clock.py`: a clock that can be set and stepped. No code in the flow reads the system clock directly.
- [x] `app/copy.py`: every product-authored string and message template, in English. No other file holds text shown to a person.
- [x] `app/flow.py`: `receive_message(person_id, text, time)`.
  - If the sender has an open offer, the text is treated as a reply (see below).
  - Otherwise the message is interpreted. `absence_urgent` or `absence_planned` with a shift opens a case, and the shift is set vacant.
  - `unclear_possible_absence` opens no case but gives the store manager a notice.
  - Other types are only logged.
  - While a case is open, a message from someone without an offer also gets the `noul` question "the person offers to take the vacant shift". At 0.8 or higher it is treated as a yes for that case.
- [x] A new case gets candidates from the rule engine and a ranking from step 4. The proposal goes to the store manager, and the 30-minute deadline starts (P1).
- [x] `manager_approves(case)` sends the questions at once. `manager_changes(case, order)` uses the manager's order.
- [x] When the deadline passes without an answer, the system sends the question to the three highest-ranked candidates at the same time. The store manager is never sent the question.
- [x] Quiet hours (P2): questions that would go out between 21:00 and 07:00 wait until 07:00. If the shift starts before then, the case is escalated at once.
- [x] A reply from someone who was asked is read with a `noul` question: the person accepts the shift. 0.8 or higher is a yes, 0.2 or lower is a no, and anything between gets the follow-up "Please reply yes or no."
- [x] A yes goes to `book` in the rule engine. A valid yes gives `BOOKED`, the others who were asked are told the shift is filled, and the manager is told. An invalid yes gets a polite no with the reason, and the case continues.
- [x] When all three have declined, or 60 minutes have passed, the question goes to the remaining candidates. When nobody is left, the case is `ESCALATED` and the manager is told.
- [x] Messages to staff use the fixed templates in `app/copy.py`. No text model is used.
- [x] Every step is logged with time, event and case. The reason for the absence is not stored in the case (P4).
- [x] `scripts/run_scenario.py`: plays Erik's scenario and prints the timeline.

**Tests** (`tests/test_flow.py`, all with `DEMO_OFFLINE=1`)

- [x] `test_erik_to_mona`: M05 at 08:12, the manager does not answer, questions go out at 08:42, Mona says yes, the shift is booked.
- [x] `test_manager_approves_at_once`: the questions go out in the same minute as the approval.
- [x] `test_tilde_yes_is_blocked`: Tilde says yes, is not booked, and the case is still open.
- [x] `test_two_yes`: Mona and Amir say yes, Mona is booked and Amir is told the shift is filled.
- [x] `test_quiet_hours`: a case at 22:30 sends its questions at 07:00.
- [x] `test_everyone_declines`: every candidate declines and the case becomes `ESCALATED`.
- [x] `test_not_an_absence`: M03 opens no case.
- [x] `test_unclear_reply`: the reply "Maybe, I'll get back to you" gets the follow-up and no booking.

**Acceptance criteria**

- [x] AC-5.1 All eight flow tests pass without network.
- [x] AC-5.2 In Erik's scenario, the time from message to first question is exactly 30 minutes.
- [x] AC-5.3 No rule violation is booked in any test.
- [x] AC-5.4 The rule tests from step 1 are still eight of eight.
- [x] AC-5.5 `python scripts/run_scenario.py` prints a readable timeline with clock times.
- [x] AC-5.6 The case log does not hold the reason for the absence, only that the shift is vacant.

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

- [x] `app/server.py`: a Flask app started with `python -m app.server`. The state is kept in memory.
- [x] `GET /` serves the page. `GET /api/state` returns chat, cases, log, clock and the metric as JSON.
- [x] `POST /api/message` with `person_id` and `text`. `POST /api/manager` with `approve` or `change` and an order. `POST /api/clock` with `start`, `pause` or `step`. `POST /api/reset` clears everything.
- [x] The demo clock starts at 2026-12-12 08:10. One second on the wall is one minute in the demo.
- [x] `app/templates/index.html`, `app/static/app.css` and `app/static/app.js`. Plain JavaScript that fetches the state once a second. No frameworks and no build chain.
- [x] `index.html` links `madder-tokens.css` first and `app.css` second.
- [x] Header: "Madder" and "Shift Cover" in plain type, the demo clock, the metric "Minutes to first question", the switches Theme and Presentation, and the buttons Start Clock, Pause and Reset.
- [x] Tabs: Live Demo and Data Model. The Data Model tab is empty until step 7.
- [x] Live Demo holds three cards side by side.
  - Staff Chat: a "Writing as" select with all 15 names and roles, a text box, Send, and Insert Example, which fills the box with that person's next line from `data/demo_script.json`. Messages show name and clock time.
  - Store Manager: the open case in one calm sentence, the ranked candidates in a table, a countdown to the deadline, and the buttons Approve and Change Order. With no open case it says "All shifts are covered."
  - System Log: one row per event with clock time, a tag (JEV, RULES, FLOW or BOOKING) and a sentence. Jev rows show the probability. Rule rows show the rule ids.
- [x] A blocked booking and its broken rules are the only places that use the destructive color.
- [x] Presentation mode scales the page by 1.5 with CSS `zoom`.
- [x] The key exists only on the server and is never sent to the browser.
- [x] `tests/test_server.py` with Flask's test client, and `tests/test_design_system.py` with the automated checks above.

**Tests**

- [x] `test_demo_script`: Erik's line from `demo_script.json` opens a case in `WAITING_FOR_MANAGER`. Stepping the clock 30 minutes gives `QUESTIONS_SENT` with three offers. Tilde's line is blocked with R5 and R6 and the case stays open. Mona's line gives `BOOKED`. The metric is 30.
- [x] `test_reset`: after a reset the chat is empty and the schedule is back to the start.
- [x] `test_no_key_in_responses`: no API response and no page holds the key.
- [x] `DEMO_OFFLINE=1 python -m pytest -q tests/test_design_system.py` passes.
- [x] By hand: `DEMO_OFFLINE=1 python -m app.server`, then run the demo script in the browser twice in a row with Reset between.

**Acceptance criteria**

- [x] AC-6.1 The three server tests pass.
- [x] AC-6.2 Every automated design system check passes.
- [x] AC-6.3 The demo script can be run twice in a row without a restart.
- [x] AC-6.4 The whole demo works with `DEMO_OFFLINE=1` and the network switched off, including the fonts falling back.
- [x] AC-6.5 For M05 the log shows the interpretation with its probability, 15 employees becoming five candidates with the reason for each one who fell away, and the ranking.
- [x] AC-6.6 When Tilde is blocked, the log names the broken rules, and this is the only red on the page.
- [x] AC-6.7 The Theme switch flips the whole page between light and dark with no color left behind.
- [x] AC-6.8 Every corner is square except the badges and switches, and no surface has a shadow.
- [x] AC-6.9 Mikael has looked at the page in light, dark and Presentation mode and confirmed that it follows the Madder Design System.
- [x] AC-6.10 All earlier tests still pass.

**Commit:** `step6: demo view on the Madder Design System`

---

## Step 7 – Data Model tab (40 min)

**Goal:** A tab that shows the data model and how the entities relate, drawn entirely from `data/model.json`.

There is no database in this prototype. Entities with storage `file` are JSON collections in `data/`. Entities with storage `memory` are created while the demo runs. The tab says so, using the `_info` text from the file.

**Tasks**

- [x] `GET /api/model` returns the contents of `data/model.json`. The path can be overridden with the environment variable `MODEL_PATH`.
- [x] The Data Model tab draws an inline SVG diagram in `app.js` from the JSON. Each entity is a square box placed on a grid from `position.col` and `position.row`.
- [x] Each box shows the entity name, a tag for its storage (FILE or RUNTIME) and its fields, with PK and FK marked.
- [x] Storage is told apart without color: a solid border for file, a dashed border for runtime. A legend explains it.
- [x] Each relationship is a hairline between its two boxes.
- [x] Selecting an entity, by click or keyboard, highlights its relationships and dims the rest. A details card shows its description, its source file and collection, a fields table (Name, Type, Key, References) and one sentence per relationship, for example "Shift takes place at Cafe (many-to-one)."
- [x] Below the diagram, a table lists every relationship: From, Field, To, Cardinality and Label.
- [x] Nothing about the model is written into `app.js` or `index.html`. Entity names, fields, positions and relationships all come from the JSON.
- [x] `tests/test_model.py`.

**Tests**

- [x] `test_model_endpoint`: `/api/model` returns 12 entities and 21 relationships.
- [x] `test_model_matches_data`: for every entity with storage `file`, the field names equal the keys of the rows in its source file and collection.
- [x] `test_relationships_are_valid`: every relationship points at an existing entity and field, and the field's `references` says the same.
- [x] `test_model_is_data_driven`: with `MODEL_PATH` pointing at a copy that has one more entity and one more relationship, `/api/model` returns 13 and 22.
- [x] `test_no_model_names_in_code`: `app.js` and `index.html` contain none of `RuleCheck`, `shift_count`, `can_open_alone` or `employment_percent`.
- [x] `DEMO_OFFLINE=1 python -m pytest -q tests/test_design_system.py` still passes.

**Acceptance criteria**

- [x] AC-7.1 The five model tests pass.
- [x] AC-7.2 The tab shows 12 boxes and 21 relationship lines.
- [x] AC-7.3 Selecting Shift highlights exactly 4 relationships. Selecting Employee highlights exactly 10.
- [x] AC-7.4 Editing `data/model.json` by hand and reloading the page changes the diagram, with no code change.
- [x] AC-7.5 File and runtime entities can be told apart in a black-and-white printout.
- [x] AC-7.6 Every automated design system check still passes, and the diagram uses no color.
- [x] AC-7.7 The tab works with `DEMO_OFFLINE=1` and the network switched off.
- [x] AC-7.8 Mikael has looked at the tab and confirmed that it follows the Madder Design System.

**Commit:** `step7: data model tab driven by model.json`

---

## Step 8 – Rehearsal and README (20 min)

**Goal:** Someone else can clone the repo and run the demo without a key.

**Tasks**

- [x] `docs/DEMO_SCRIPT.md` with the six moments below and the exact text to type.
  1. Reset. Write as Erik and use Insert Example: "Hi Karin, woke up with a fever and a sore throat 🤒 won't be able to open tomorrow, sorry!! Hope someone can cover". Point at the log: the message is read as an urgent absence, linked to Sunday's opening shift at Söder, and 15 employees become five candidates.
  2. Press Start Clock. As Karin, the store manager, do nothing. Thirty demo minutes pass in thirty seconds.
  3. The system asks the three best candidates.
  4. Write as Tilde: "I can do it". The booking is blocked, because she is under 18 and has never opened.
  5. Write as Mona: "Yes, I'll take it". The shift is booked and Karin is told. The metric shows 30 minutes.
  6. Open the Data Model tab and select Case to show how a message becomes a booking.
- [x] Run the demo script against Jev once, so that every answer is in `cache/jev/`. Commit the cache.
- [x] README: what the repo shows, how to run it, what is measured, the results from steps 3 and 4, and the limitations.
- [x] The README must state these limitations: all data is invented, the rules are simplified and are not the agreement text, ten messages and 15 wishes are too few for conclusions, and the chat is simulated.
- [x] Add an MIT license.
- [x] Set the tag `v0.1` and push.

**Tests**

- [x] In a new folder: `git clone`, install the requirements, then `DEMO_OFFLINE=1 python -m app.server`. The demo script works without `.env`.
- [x] `python -m pytest -q` passes in the new folder.
- [ ] `git log -p | grep -c "sk-or"` prints `0`.

**Acceptance criteria**

- [x] AC-8.1 A fresh clone runs the whole demo without a key.
- [x] AC-8.2 No secret is in the git history. Checked with `git log -p | grep -cE "sk-or-v1-[0-9a-f]{40,}"`, which prints 0; the plain `sk-or` count is 10, all from this plan and the fake keys in the tests.
- [x] AC-8.3 The README states the four limitations.
- [x] AC-8.4 All tests pass.
- [x] AC-8.5 Every document, interface text and example in the repo is in English.

**Commit:** `step8: demo script, README and v0.1`

---

## Step 9 – Scripted demo, flow comparison and rules tab (60 min)

Added after v0.1 at Mikael's request.

**Goal:** One button plays the whole story on its own, a tab shows the old flow next to the new one, and a tab lists the rules with their sources.

**Tasks**

- [x] `app/demo_story.json`: the scripted steps with demo times. Friday afternoon chatter from colleagues, a jump to Saturday 08:10, Erik's sick note (the same text as in `data/demo_script.json`), colleagues wishing Erik well, Karin approving after 25 minutes, Tilde blocked, Amir declining, Mona booked.
- [x] `POST /api/story` with `start` and `stop`. The server plays each step when the demo clock passes its time. Reset stops the story. `POST /api/clock` also accepts `set` with a time.
- [x] A Start Demo button on the Live Demo tab. The clock starts on its own. The staff chat still works while the story runs.
- [x] Every Jev answer the story needs is in `cache/jev/`, so the button works offline.
- [x] A Flow Comparison tab: the old flow, with the step where it stopped, above the new flow. Text in `app/copy.py`, both stories invented.
- [x] A Rules tab: every rule from `data/rules.json` with id, kind, text, source and how the prototype meets it.
- [x] `tests/test_story.py`.

**Tests**

- [x] `test_story_starts_on_friday_and_opens_no_case_before_erik`: four Friday messages, all read by Jev, no case.
- [x] `test_story_plays_to_a_booking_with_karin_approving_at_25_minutes`: BOOKED, metric 25, Karin's approval logged at 08:35, exactly one blocked row (R5, R6), the colleagues' wishes in the chat.
- [x] `test_story_erik_line_matches_the_demo_script`.
- [x] `test_reset_stops_the_story`.
- [x] `test_rules_tab_lists_every_rule_with_its_source`.
- [x] `test_flow_comparison_tab_is_on_the_page`.
- [x] `DEMO_OFFLINE=1 python -m pytest -q tests/test_design_system.py` still passes.

**Acceptance criteria**

- [x] AC-9.1 Start Demo plays from Friday chatter to Mona's booking without anyone typing, offline.
- [x] AC-9.2 The Friday messages and the get-well wishes are read by Jev and open no case; Erik's message opens one.
- [x] AC-9.3 Karin approves at 08:35 and the metric shows 25.
- [x] AC-9.4 The Flow Comparison tab shows where the old flow stopped and how the new flow ends.
- [x] AC-9.5 The Rules tab lists all 12 rules with their sources.
- [x] AC-9.6 Every automated design system check still passes.
- [x] AC-9.7 Mikael has looked at the three additions and confirmed that they follow the Madder Design System.

**Commit:** `step9: scripted demo, flow comparison and rules tab`

---

## Step 10 – Demo pace, log demo, why Mona and a clear ending (60 min)

Added after v0.2 at Mikael's request.

**Goal:** The scripted demo runs slowly enough to follow, the System Log tab has its own faster Start Demo, the Store Manager card tells why Mona was booked, and the demo ends with a clear message that Mona has the shift and nothing else needs attention.

**Tasks**

- [x] `app/clock.py`: the clock gets a pace in wall seconds per demo minute. Default 1. `Clock.set_pace(seconds_per_minute)`.
- [x] `app/demo_story.json`: `"paces": {"live": 2, "log": 1}`. Chat lines at least four demo minutes apart: Friday 15:31, 15:35, 15:39, 15:43, jump at 15:46; Saturday 08:10 Erik, 08:14, 08:18, 08:22 wishes, 08:35 approve, 08:39 Tilde, 08:43 Amir, 08:47 Mona. The metric stays 25.
- [x] `POST /api/story` `start` takes `pace` (`live` or `log`) and sets the clock pace. `stop` and `POST /api/reset` set the pace back to 1.
- [x] A Start Demo button on the System Log tab, next to the one on Live Demo. Both are disabled while a story runs. The status says `played / total` while running and "Demo finished" when done.
- [x] Each candidate in `/api/state` carries what Jev read: the wish note, earlier shifts at the cafe and travel minutes. Nothing from `data/answer_key.json`.
- [x] The Store Manager card lists, under the table, one line per candidate with the note Jev read and the two numbers. After a booking it adds one code-built sentence: who was booked, their rank, wants more, fit, and that every rule passed at booking. Templates in `app/copy.py`, no text model.
- [x] A clear ending: when the case is BOOKED and no other case is open, the card shows a strong status block, "Mona has Sunday 08:30-16:30 at Söder. No other shift needs your attention right now." Text from templates, name and shift from the state. Monochrome, no red.
- [x] `app/copy.py` `FLOW_STORIES`, `docs/DEMO_SCRIPT.md` and `README.md` updated: new times, the two paces, and a short paragraph on why Mona got the highest fit and was booked.
- [x] `tests/test_story.py` extended, `tests/test_clock.py` created.

**Tests**

- [x] `test_clock_pace_slows_the_demo_minute`: at pace 2, two wall seconds are one demo minute.
- [x] `test_story_start_sets_the_pace_and_reset_restores_it`: `live` gives 2, `log` gives 1, reset gives 1.
- [x] `test_story_lines_are_at_least_four_demo_minutes_apart`: every pair of neighbouring message steps on the same day.
- [x] `test_story_plays_to_a_booking_with_karin_approving_at_25_minutes` still passes with the new times.
- [x] `test_candidates_carry_what_jev_read`: note, earlier shifts and travel minutes per candidate; no key from the answer key.
- [x] `test_booked_case_says_no_other_shift_needs_attention`: after the booking the state has `all_clear` true and the sentence names Mona and the shift.
- [x] `test_system_log_tab_has_a_start_demo_button`.
- [x] `DEMO_OFFLINE=1 python -m pytest -q tests/test_design_system.py` still passes.

**Acceptance criteria**

- [x] AC-10.1 Start Demo on Live Demo plays in about two minutes, with at least eight seconds between chat lines, and the metric shows 25.
- [x] AC-10.2 Start Demo on System Log plays at one second per demo minute, with the log in view while it runs.
- [x] AC-10.3 The Store Manager card shows what Jev read for each candidate and, after the booking, one sentence on why Mona was booked.
- [x] AC-10.4 After the booking the card says clearly that Mona has the shift and that no other shift needs attention. The story status says "Demo finished".
- [x] AC-10.5 `docs/DEMO_SCRIPT.md` and `README.md` tell the two paces and why Mona got the highest fit.
- [x] AC-10.6 Every automated design system check still passes.
- [x] AC-10.7 Mikael has looked at the page and confirmed that it follows the Madder Design System.

**Commit:** `step10: demo pace, log demo, why Mona and a clear ending`

---

## Step 11 – Overview tab with filled shifts and sick risk (60 min)

Added after v0.3 at Mikael's request.

**Goal:** A first tab, Overview, shows the three cafes over the next three days: how many shifts are filled, and Jev's probability that someone on the day's roster reports sick. It follows the flow live.

**Tasks**

- [x] `app/risk.py`: `build_request(cafe, date, roster)` and `sick_risk(cafe, date, roster)`. One noul question per cafe and day. The state holds the cafe, the weekday and date, and for each staffed shift: the person's first name, the shift's time and type, hours planned that week, days worked in a row up to that day, whether a late shift comes right before an early one, and the wish note. No minute of the clock, no answer key. Memoised per roster in the process, cached on disk by Jev.
- [x] `GET /api/overview` (not `/api/state`, see deviations) gives `overview`: the three days from the demo clock's day, and per cafe and day `filled`, `total`, `shift_ids` with their status, and `risk` (0 to 1, or null when Jev cannot be asked offline). Filled is counted from the flow's schedule, so Erik's shift turns vacant when the case opens and filled again when Mona is booked.
- [x] An Overview tab first in the tab row and selected on load. A grid: one row per cafe, one column per day. Each cell shows filled of total as one box per shift (dark when filled, outlined when vacant), and the sick risk as a number with a hairline meter. No names on the overview. Text in `app/copy.py`.
- [x] A short description on the tab: what the risk is, what Jev reads, and that it is a signal, never a rule, and books nothing.
- [x] Every Jev answer the story and the hand demo need is in `cache/jev/`: the planned rosters for Friday to Wednesday, Sunday Söder with the opening vacant, and with Mona on it.
- [x] `README.md` and `docs/DEMO_SCRIPT.md` mention the tab. Limitation noted: `data/model.json` is generated and checksummed, so the risk is not added to the Data Model tab.
- [x] `tests/test_risk.py` and `tests/test_overview.py`.

**Tests**

- [x] `test_risk_request_holds_the_roster_load_and_notes`: the state has the fields above for Sunday at Söder, and no minute.
- [x] `test_risk_is_a_probability`: offline, from the cache, 0 to 1.
- [x] `test_overview_shows_three_days_from_the_clock_day`: Saturday start gives Sat, Sun, Mon; three cafes; every cell 2 of 2.
- [x] `test_overview_follows_the_flow`: after Erik's message Sunday Söder is 1 of 2; after Mona's booking 2 of 2.
- [x] `test_overview_window_moves_with_the_clock`: set the clock to Monday and the days are Mon, Tue, Wed.
- [x] `test_overview_tab_is_first_and_selected`.
- [x] `test_overview_risk_is_null_not_an_error_offline` when the roster has no saved answer.
- [x] `DEMO_OFFLINE=1 python -m pytest -q tests/test_design_system.py` still passes.

**Acceptance criteria**

- [x] AC-11.1 The Overview tab is first, selected on load, and shows three cafes over three days with filled shifts and a sick risk, offline.
- [x] AC-11.2 During Start Demo, Sunday at Söder goes from 2 of 2 to 1 of 2 when Erik's case opens, and back to 2 of 2 when Mona is booked.
- [x] AC-11.3 The risk comes from one Jev question per cafe and day, logged in the System Log as a Jev row with its probability when it is first asked.
- [x] AC-11.4 Nothing on the overview names a person, and nothing in the risk is used by the rules or the flow.
- [x] AC-11.5 Every automated design system check still passes.
- [x] AC-11.6 Mikael has looked at the tab and confirmed that it follows the Madder Design System.

**Deviations:** the overview is its own endpoint, `GET /api/overview`, polled while the tab is open, so the Jev rows for the risk appear only once the tab has been shown and `/api/state` stays as it was. The risk is remembered per roster on the server, not in `app/risk.py`, so a reset forgets it.

**Commit:** `step11: overview tab with filled shifts and sick risk`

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
| 2026-12-12 | The Jev state for a message holds the weekday, date and part of day, not the minute, so the demo finds its saved answer whenever a line is typed. |
| 2026-12-12 | The scripted demo lives in `app/demo_story.json`, not in `data/`, because the data files are checksummed and generated. |
| 2026-12-12 | A reply is read with two noul questions, accepts and declines, because Jev reads a maybe as a confident no on a single accepts question. Yes at accepts 0.8 or higher, no at declines 0.8 or higher, otherwise a follow-up. |
| 2026-12-12 | The story sets the clock's pace: two wall seconds per demo minute from Live Demo, one from System Log. Reset and hand use go back to one. Supersedes the one-second row above. |
| 2026-12-12 | Sick risk is one Jev noul per cafe and day, read from the roster's load and wish notes. It is a signal on the Overview tab, never a rule, and it books nothing. |

## Open questions

Add new questions here instead of guessing.

- [x] The repo name on GitHub: `shift-cover-demo`.
