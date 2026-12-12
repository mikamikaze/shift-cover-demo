"""The demo clock. Nothing in the flow reads the system clock: it asks this one.

Paused, it stands still and can be set or stepped. Running, it moves at a pace: wall seconds per demo minute, 1 by default.
"""
import datetime as dt
import time

DEFAULT_PACE = 1


class Clock:
    """A clock that can be set, stepped, started and paused. One instance per demo or test."""

    def __init__(self, start, wall=time.monotonic):
        self._base = start
        self._wall = wall
        self._running = False
        self._started_wall = None
        self._pace = DEFAULT_PACE

    def now(self):
        if not self._running:
            return self._base
        elapsed = self._wall() - self._started_wall
        return self._base + dt.timedelta(minutes=elapsed / self._pace)

    def set(self, moment):
        self._base = moment
        if self._running:
            self._started_wall = self._wall()

    def step(self, minutes=1):
        self.set(self.now() + dt.timedelta(minutes=minutes))
        return self.now()

    def start(self):
        if not self._running:
            self._started_wall = self._wall()
            self._running = True

    def pause(self):
        self._base = self.now()
        self._running = False

    def set_pace(self, seconds_per_minute):
        """Change the pace from now on. The time already shown stays."""
        self.set(self.now())
        self._pace = seconds_per_minute

    @property
    def pace(self):
        return self._pace

    @property
    def running(self):
        return self._running
