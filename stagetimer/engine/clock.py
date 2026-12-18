"""Where the engine gets the time from.

The timer never calls ``time`` or ``datetime`` directly. It asks a clock, so
tests (and simulations) can pass a fake one and move time by hand.
"""

import time
from datetime import datetime


class SystemClock:
    """The real clock."""

    def monotonic(self) -> float:
        """Seconds from an arbitrary start point; never jumps when the wall clock changes."""
        return time.monotonic()

    def now(self) -> datetime:
        """Local time of day, for the clock readout."""
        return datetime.now()


class FakeClock:
    """A clock that only moves when told to. Handy in tests and examples."""

    def __init__(self, start: float = 1000.0, now: datetime = None):
        self.t = start
        self._now = now or datetime(2026, 1, 1, 9, 0, 0)

    def monotonic(self) -> float:
        return self.t

    def now(self) -> datetime:
        return self._now

    def advance(self, seconds: float):
        self.t += seconds
