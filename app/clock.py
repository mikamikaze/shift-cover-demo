"""The demo clock. Nothing in the flow reads the system clock: it asks this one.

Paused, it stands still and can be set or stepped. Running, one wall second is one demo minute.
"""
import datetime as dt
import time

MINUTES_PER_WALL_SECOND = 1


class Clock:
    """A clock that can be set, stepped, started and paused. One instance per demo or test."""

    def __init__(self, start, wall=time.monotonic):
        self._base = start
        self._wall = wall
        self._running = False
        self._started_wall = None

    def now(self):
        if not self._running:
            return self._base
        elapsed = self._wall() - self._started_wall
        return self._base + dt.timedelta(minutes=elapsed * MINUTES_PER_WALL_SECOND)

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

    @property
    def running(self):
        return self._running
