"""Tunable numbers. Change them here, never in the questions."""

# Ranking: score = WEIGHT_WANTS_MORE_HOURS * wants_more_hours + WEIGHT_FIT * fit / (len(FIT_LEVELS) - 1)
WEIGHT_WANTS_MORE_HOURS = 0.6
WEIGHT_FIT = 0.4
FIT_LEVELS = ["unsuitable", "hesitant", "good_fit"]

# Flow
MANAGER_MINUTES = 30          # P1: the store manager's time to approve or change the proposal
ASK_AT_ONCE = 3               # the highest-ranked candidates asked at the same time
REASK_MINUTES = 60            # when nobody has answered, the remaining candidates are asked
QUIET_START_HOUR = 21         # P2: no questions to staff between 21:00 and 07:00
QUIET_END_HOUR = 7
YES_THRESHOLD = 0.8           # "accepts" at or above this is a yes
NO_THRESHOLD = 0.8            # "declines" at or above this is a no; anything else gets a follow-up
OFFER_THRESHOLD = 0.8         # a message from someone without an offer counts as a yes at or above this
