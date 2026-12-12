"""Tunable numbers. Change them here, never in the questions."""

# Ranking: score = WEIGHT_WANTS_MORE_HOURS * wants_more_hours + WEIGHT_FIT * fit / (len(FIT_LEVELS) - 1)
WEIGHT_WANTS_MORE_HOURS = 0.6
WEIGHT_FIT = 0.4
FIT_LEVELS = ["unsuitable", "hesitant", "good_fit"]
