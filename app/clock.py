"""The demo clock. Nothing in the flow reads the system clock: it asks this one."""
import datetime as dt


class Clock:
    """A clock that can be set and stepped. One instance per demo or test."""

    def __init__(self, start):
        self._now = start

    def now(self):
        return self._now

    def set(self, moment):
        self._now = moment

    def step(self, minutes=1):
        self._now += dt.timedelta(minutes=minutes)
        return self._now
