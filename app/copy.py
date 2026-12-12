"""Every product-authored string. Calm, factual, second person. No emoji and no exclamation marks.

Title Case for tabs and actions, sentence case for prose. Chat messages typed by the personas are user content.
"""

BRAND = "Madder"
PRODUCT = "Shift Cover"

TAB_LABELS = {"overview": "Overview", "live": "Live Demo", "log": "System Log", "flows": "Flow Comparison", "rules": "Rules", "model": "Data Model"}
ACTION_LABELS = {
    "send": "Send", "insert_example": "Insert Example", "approve": "Approve", "change_order": "Change Order",
    "start_clock": "Start Clock", "pause": "Pause", "reset": "Reset", "theme": "Theme", "presentation": "Presentation",
    "start_demo": "Start Demo",
}
CARD_TITLES = {"chat": "Staff Chat", "manager": "Store Manager", "log": "System Log", "overview": "Three Days Ahead"}
METRIC_LABEL = "Minutes to first question"
WRITING_AS = "Writing as"
NO_OPEN_CASE = "All shifts are covered."
LOG_TAGS = {"jev": "JEV", "rules": "RULES", "flow": "FLOW", "booking": "BOOKING"}
# What each tag means on the page. Jev is the decision model, the rest is code.
LOG_SOURCES = {
    "JEV": {"label": "Jev", "text": "Jev, the decision model. The detail is a probability."},
    "RULES": {"label": "Rules", "text": "Hard-coded rules R1 to R6 in app/rules.py. The detail is the rule ids."},
    "FLOW": {"label": "Flow", "text": "Fixed process steps in code. Deadlines, proposals, questions."},
    "BOOKING": {"label": "Booking", "text": "A shift booked after the rule engine checked it."},
}

# Messages to staff. Fixed templates, no text model.
QUESTION = "Hi {name}. {shift} is vacant. Can you take it? Reply yes or no."
FOLLOW_UP = "Please reply yes or no."
BOOKED = "The shift is yours. Thank you."
BOOKED_WITH_EXCEPTION = "The store manager has approved. The shift is yours."
FILLED = "Thanks, {name}. The shift has already been filled."
BLOCKED = "Thanks, {name}. {reason}"
DECLINED = "Thanks, {name}. Noted."
RULE_REASONS = {
    "R1": "You would not get 11 hours of rest before this shift.",
    "R2": "You would not get 36 hours of rest in a row that week.",
    "R3": "You would have more than 10 paid hours that day.",
    "R4": "You already have a shift that day.",
    "R5": "Opening at {cafe} requires having opened there before.",
    "R6": "This is an opening shift, and you cannot take those yet.",
}

# Messages to the store manager.
MANAGER_PROPOSAL = "{shift} is vacant. The proposal is {names}. You have until {deadline} to approve or change the order."
MANAGER_BOOKED = "{name} has taken {shift}."
MANAGER_ESCALATED = "Nobody could take {shift}. It needs your attention."
MANAGER_NOTICE = "{name} may not be able to work {shift}. You may want to check."
MANAGER_NOTICE_NO_SHIFT = "{name} may not be able to work. You may want to check."

# Store Manager card.
ALL_CLEAR = "{name} has {shift}. No other shift needs your attention right now."
CASE_SENTENCE = {
    "WAITING_FOR_MANAGER": "{shift} is vacant. The proposal below goes out at {deadline} unless you act.",
    "QUESTIONS_SENT": "{shift} is vacant. {count} candidates have been asked.",
    "BOOKED": "{shift} is covered by {name}.",
    "ESCALATED": "{shift} is still vacant and needs your attention.",
}

# System Log sentences.
LOG = {
    "message_read": "{name}'s message read as {kind}{shift_part}.",
    "no_case": "No case opened for {name}'s message.",
    "notice": "The store manager has been given a notice about {name}.",
    "case_opened": "Case {case_id} opened: {shift} is vacant.",
    "excluded": "{name} falls away: {reason}.",
    "absent": "{name} reported absent.",
    "candidates": "{total} employees become {count} candidates: {names}.",
    "ranked": "Ranked: {ranking}.",
    "proposal_sent": "Proposal sent to {manager}. Deadline {deadline}.",
    "manager_approved": "{manager} approved the proposal.",
    "manager_changed": "{manager} changed the order to {names}.",
    "deadline_passed": "Deadline passed without an answer from {manager}.",
    "quiet_hours": "Quiet hours. The questions wait until {until}.",
    "questions_sent": "Questions sent to {names}.",
    "reply_read": "{name}'s reply read as {verdict}.",
    "offer_read": "{name} offers to take the shift.",
    "follow_up": "{name} asked to reply yes or no.",
    "declined": "{name} declined.",
    "rules_passed": "Rules checked for {name}: all pass.",
    "rules_broken": "Rules checked for {name}: {broken} broken. Booking blocked.",
    "booked": "{name} booked on {shift}. {manager} told.",
    "already_filled": "{name} said yes, but the shift was already filled.",
    "reask": "The remaining candidates are asked: {names}.",
    "escalated": "Nobody is left to ask. Case {case_id} escalated to {manager}.",
    "jev_error": "Jev could not be asked. {detail}",
    "sick_risk": "Sick risk for {cafe} on {day} read by Jev.",
}

KIND_NAMES = {
    "absence_urgent": "an urgent absence", "absence_planned": "a planned absence", "swap": "a swap request",
    "late": "a late arrival", "wants_more_hours": "a wish for more hours", "operations": "an operations matter",
    "unclear_possible_absence": "an unclear possible absence", "other": "something else",
}


def shift_text(shift, cafe_name):
    """A shift in plain words: 'Sunday 2026-12-13 08:30-13:30, opening shift at Tre Koppar Söder'."""
    return f"{shift['weekday_long']} {shift['date']} {shift['start']}-{shift['end']}, {shift['shift_type']} shift at {cafe_name}"

# Demo page text that JavaScript needs at runtime. Everything else is rendered into the page.
UI = {
    "system": "System",
    "to": "to",
    "no_value": "-",
    "chat_empty": "No messages yet.",
    "log_empty": "Nothing has happened yet.",
    "countdown": "The questions go out in {minutes} min unless you act.",
    "countdown_now": "The questions are going out.",
    "questions_sent_at": "Questions went out at {time}.",
    "probability": "p {value}",
    "move_up": "Up",
    "storage": {"file": "File", "memory": "Runtime"},
    "keys": {"pk": "PK", "fk": "FK", "pk-fk": "PK FK", "": ""},
    "model_hint": "Select an entity, by click or keyboard, to see its fields and relationships.",
    "model_source": "Source: {source}, collection {collection}.",
    "model_runtime": "Created while the demo runs. Not stored in a file.",
    "relationship_sentence": "{from_name} {label} {to_name} ({cardinality}).",
    "sources": {tag: source["label"] for tag, source in LOG_SOURCES.items()},
    "offer_status": {"sent": "asked", "declined": "declined", "accepted": "booked", "filled": "filled",
                     "blocked": "blocked", "": ""},
    "story_done": "Demo finished",
    "filled_of": "{filled} of {total} filled",
    "sick_risk": "Sick risk",
    "shift_type": {"opening": "Opening", "closing": "Closing"},
    "jev_read_title": "What Jev read",
    "jev_read_text": "Jev read each candidate's wish note and gave two numbers. Code weighed them and ranked.",
    "candidate_line": "{name}: {shifts} earlier shifts at the cafe, {travel} min away. Note: {note}",
    "why_booked": "{name} was ranked {rank} of {count} and gave the first valid yes. Wants more {wants_more}, fit {fit} of 2. Every rule passed at booking.",
}
TABLE_HEADERS = {
    "rank": "Rank", "name": "Name", "score": "Score", "wants_more": "Wants more", "fit": "Fit", "status": "Status",
    "time": "Time", "tag": "Source", "event": "Event", "detail": "Detail",
    "type": "Type", "key": "Key", "references": "References",
    "id": "Id", "kind": "Kind", "rule": "Rule", "source": "Source", "in_prototype": "In the Prototype", "when": "When",
    "from": "From", "field": "Field", "to": "To", "cardinality": "Cardinality", "label": "Label",
}
# The Flow Comparison tab. Both stories are invented.
FLOW_STORIES = {
    "before": {
        "title": "Last time, without Shift Cover",
        "text": "What happened when Erik fell ill before. Invented, but typical.",
        "steps": [
            {"when": "Saturday 08:10", "text": "Erik texts Karin that he is sick and cannot open on Sunday."},
            {"when": "08:10 to 11:40", "text": "Karin is on the floor at Söder with her phone in the back room. She does not see the text."},
            {"when": "11:40", "text": "Karin reads the text, three and a half hours later, and starts calling."},
            {"when": "11:40 to 14:00", "text": "Mona, Hanna and Amir, one by one. Two do not pick up. One says no."},
            {"when": "Sunday 08:30", "text": "Nobody was found. Karin opens Söder herself after a full Saturday, and nobody checked the rest rules.", "stopped": True},
        ],
    },
    "after": {
        "title": "Now, with Shift Cover",
        "text": "The same Saturday with the system in the chat.",
        "steps": [
            {"when": "Saturday 08:10", "text": "Erik writes in the staff chat. Jev reads it as an urgent absence about Sunday's opening shift."},
            {"when": "08:10", "text": "The rules take 15 employees down to five candidates. Jev reads their wish notes and the five are ranked."},
            {"when": "08:10", "text": "Karin gets the proposal and 30 minutes to approve it or change the order."},
            {"when": "08:35", "text": "Karin approves. Had she not, the system would have sent the questions itself at 08:40."},
            {"when": "08:35", "text": "The three best candidates are asked at the same time. Every yes is checked by the rules before a booking."},
            {"when": "08:47", "text": "Mona is booked. Hanna and Amir are told the shift is filled. Karin is told. 25 minutes from message to first question.", "booked": True},
        ],
    },
}
FLOW_MARKS = {"stopped": "Stopped here", "booked": "Booked"}

# The Rules tab. How the prototype meets each rule, by rule id. Rules not listed here are only shown.
RULES_DESCRIPTION = "The rules the system follows. Hard rules are checked in code by the rule engine, never by Jev. Process rules shape the flow."
RULE_SOURCE_NOTE = "Collective agreement rules are a simplified reading of the Visita and HRF agreement. They are not the agreement text and not legal advice. House rules are invented for the demo."
RULE_IN_PROTOTYPE = {
    "R1": "Checked by the rule engine at every booking.",
    "R2": "Checked by the rule engine at every booking.",
    "R3": "Checked by the rule engine at every booking.",
    "R4": "Checked by the rule engine at every booking.",
    "R5": "Checked by the rule engine at every booking.",
    "R6": "Checked by the rule engine at every booking.",
    "R7": "Met by asking. A yes in the chat is the consent.",
    "R8": "Met by asking. A no in the chat is accepted, and nobody is booked without a yes.",
    "P1": "The 30-minute deadline on the Store Manager card.",
    "P2": "Questions due in the night wait until 07:00.",
    "P3": "A store manager on a day off is ranked last and not asked in the first round.",
    "P4": "The case stores the vacant shift, never the reason.",
}
RULE_KINDS = {"hard": "Hard rule", "process": "Process rule"}

MODEL_LEGEND = {"file": "Solid border: stored in a JSON file in data/.", "memory": "Dashed border: created while the demo runs."}
MODEL_CARD_TITLES = {"diagram": "Entities and Relationships", "details": "Selected Entity", "table": "All Relationships"}
PAGE = {
    "overview_description": "Each cafe over the next three days: shifts filled, and Jev's probability that someone on the day's roster reports sick. Jev reads the roster's load and wish notes: hours that week, days in a row, a late shift before an early one. The risk is a signal, never a rule. It books nothing, and the rules never read it.",
    "overview_legend": "A dark box is a filled shift, an outlined box a vacant one. The meter is the risk from 0 to 1.",
    "chat_description": "Pick a person and write as them.",
    "manager_description": "The proposal, the deadline and your decision.",
    "log_description": "What the system does, step by step. Jev gives probabilities. Code decides.",
    "story_description": "Start Demo plays the whole story on its own: Friday chatter, Erik's sick note on Saturday, Karin approving after 25 minutes, a blocked yes and a booking. You can still write in the chat while it runs.",
    "flows_description": "The old flow and the new one, side by side.",
    "message_placeholder": "Write a message",
    "demo_clock": "Demo clock",
}
