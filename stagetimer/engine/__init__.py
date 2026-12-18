"""The StageTimer engine: the core timer API.

Pure Python. It has no user interface and does no file or network I/O, so it
can be driven by the desktop app, a script, a test or any new front end.
Import everything you need from here::

    from stagetimer.engine import Timer, TimerConfig, Presets, Schedule

    timer = Timer(TimerConfig(warn_seconds=60), duration=300)
    timer.on("state_changed", lambda state: print(state["timer_text"]))
    timer.start()
    timer.tick()   # call regularly (about every 100 ms)

See ``docs/ARCHITECTURE.md`` for how the pieces fit together.
"""

from .alerts import LEVEL_DANGER, LEVEL_NORMAL, LEVEL_WARN, LEVELS, level_for
from .clock import FakeClock, SystemClock
from .config import FLASH_SECONDS, MAX_DURATION, TimerConfig
from .events import EventEmitter
from .formatting import MINUS, format_seconds, short_time
from .presets import Presets
from .schedule import SCHEDULE_MAX_SECONDS, Schedule, clean_segments
from .state import MODES, TimerState
from .timer import Timer

__all__ = [
    "Timer", "TimerConfig", "TimerState", "Presets", "Schedule", "EventEmitter",
    "SystemClock", "FakeClock",
    "MODES", "LEVELS", "LEVEL_NORMAL", "LEVEL_WARN", "LEVEL_DANGER", "level_for",
    "FLASH_SECONDS", "MAX_DURATION", "SCHEDULE_MAX_SECONDS",
    "format_seconds", "short_time", "MINUS", "clean_segments",
]
