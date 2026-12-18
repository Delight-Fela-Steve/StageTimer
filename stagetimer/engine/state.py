"""The snapshot of the timer that every view renders."""

from dataclasses import asdict, dataclass

MODES = ("timer", "clock", "black", "test")


@dataclass(frozen=True)
class TimerState:
    """Everything a view needs to draw the timer at one moment.

    Attributes:
        mode: what the output shows: "timer", "clock", "black" or "test".
        timer_text: the countdown as text, e.g. "05:00", or "\u221200:15" in overtime.
        level: "normal", "warn" or "danger" (see :mod:`stagetimer.engine.alerts`).
        timer_visible: False during the off half of the flash after zero.
        remaining: seconds left (negative in overtime).
        running: True while counting down.
        overtime: True at or past zero.
        clock_text: time of day as HH:MM:SS.
        message: note shown to the presenter, or "".
    """

    mode: str
    timer_text: str
    level: str
    timer_visible: bool
    remaining: float
    running: bool
    overtime: bool
    clock_text: str
    message: str

    def to_dict(self) -> dict:
        """Plain dict (JSON friendly). This is what views and the web view receive."""
        return asdict(self)
