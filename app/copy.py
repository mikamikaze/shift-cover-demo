"""Every product-authored string. Calm, factual, second person. No emoji and no exclamation marks.

Title Case for tabs and actions, sentence case for prose. Chat messages typed by the personas are user content.
"""

BRAND = "Madder"
PRODUCT = "Shift Cover"

TAB_LABELS = {"live": "Live Demo", "log": "System Log", "model": "Data Model"}
ACTION_LABELS = {
    "send": "Send", "insert_example": "Insert Example", "approve": "Approve", "change_order": "Change Order",
    "start_clock": "Start Clock", "pause": "Pause", "reset": "Reset", "theme": "Theme", "presentation": "Presentation",
}
CARD_TITLES = {"chat": "Staff Chat", "manager": "Store Manager", "log": "System Log"}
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
}
TABLE_HEADERS = {
    "rank": "Rank", "name": "Name", "score": "Score", "wants_more": "Wants more", "fit": "Fit", "status": "Status",
    "time": "Time", "tag": "Source", "event": "Event", "detail": "Detail",
    "type": "Type", "key": "Key", "references": "References",
    "from": "From", "field": "Field", "to": "To", "cardinality": "Cardinality", "label": "Label",
}
MODEL_LEGEND = {"file": "Solid border: stored in a JSON file in data/.", "memory": "Dashed border: created while the demo runs."}
MODEL_CARD_TITLES = {"diagram": "Entities and Relationships", "details": "Selected Entity", "table": "All Relationships"}
PAGE = {
    "chat_description": "Pick a person and write as them.",
    "manager_description": "The proposal, the deadline and your decision.",
    "log_description": "What the system does, step by step. Jev gives probabilities. Code decides.",
    "message_placeholder": "Write a message",
    "demo_clock": "Demo clock",
}
