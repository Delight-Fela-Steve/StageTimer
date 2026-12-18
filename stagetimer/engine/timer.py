"""The countdown timer: the single source of truth for timer state.

Pure Python: no Qt, no files, no network. Something outside (the app's Qt
bridge, a test, a script) calls :meth:`Timer.tick` about ten times a second;
the timer works out the new state and announces it through events.

Events (subscribe with ``timer.on(name, callback)``):

``state_changed(state: dict)``
    After every tick and every command. The dict is :meth:`TimerState.to_dict`.
``threshold_crossed(name: str)``
    Once when a running countdown passes "warn", "danger" or "zero".
``running_changed(running: bool)``
    When the countdown starts or stops.
``duration_changed(seconds: int)``
    When the set duration changes.

Example::

    from stagetimer.engine import Timer

    timer = Timer(duration=5 * 60)
    timer.on("threshold_crossed", print)
    timer.start()
    while timer.running:
        timer.tick()
        time.sleep(0.1)
"""

import math
import threading

from . import alerts
from .clock import SystemClock
from .config import FLASH_SECONDS, MAX_DURATION, TimerConfig
from .events import EventEmitter
from .formatting import MINUS, format_seconds
from .state import MODES, TimerState


class Timer(EventEmitter):
    def __init__(self, config: TimerConfig = None, duration: int = 15 * 60, clock=None):
        super().__init__()
        self.config = config or TimerConfig()
        self.clock = clock or SystemClock()
        self.duration = self._clamp(duration)
        self._remaining = float(self.duration)  # used while stopped or paused
        self._end_time = None  # monotonic target while running
        self.mode = "timer"
        self.message = ""
        self._last_remaining = self._remaining
        self._lock = threading.Lock()
        self._snapshot = {}
        self.refresh()

    # ----- queries -------------------------------------------------------

    @property
    def running(self) -> bool:
        return self._end_time is not None

    def remaining(self) -> float:
        """Seconds left right now (negative in overtime)."""
        if self._end_time is not None:
            return self._end_time - self.clock.monotonic()
        return self._remaining

    def snapshot(self) -> dict:
        """Thread-safe copy of the latest state dict (the web server reads it from its own thread)."""
        with self._lock:
            return dict(self._snapshot)

    # ----- commands ------------------------------------------------------

    def configure(self, config: TimerConfig):
        """Change thresholds or overtime behaviour; takes effect immediately."""
        self.config = config
        self.refresh()

    def set_duration(self, seconds: int):
        """Set the duration (clamped to 0..99:59:59). While stopped, the display shows it at once."""
        seconds = self._clamp(seconds)
        self.duration = seconds
        self.emit("duration_changed", seconds)
        if not self.running:
            self._remaining = float(seconds)
            self._last_remaining = self._remaining
        self.refresh()

    def start(self):
        if self.running:
            return
        if self._remaining <= 0 and not self.config.allow_overtime:
            return
        self._end_time = self.clock.monotonic() + self._remaining
        self._last_remaining = self._remaining
        self.emit("running_changed", True)
        self.refresh()

    def pause(self):
        if not self.running:
            return
        self._remaining = self.remaining()
        self._end_time = None
        self.emit("running_changed", False)
        self.refresh()

    def toggle(self):
        """Start if stopped, pause if running."""
        if self.running:
            self.pause()
        else:
            self.start()

    def reset(self):
        """Stop and go back to the set duration."""
        was_running = self.running
        self._end_time = None
        self._remaining = float(self.duration)
        self._last_remaining = self._remaining
        if was_running:
            self.emit("running_changed", False)
        self.refresh()

    def jog(self, seconds: int):
        """Add (or, if negative, remove) time, even while running."""
        if self.running:
            self._end_time += seconds
            # Do not re-fire thresholds we jump back above.
            self._last_remaining = self.remaining()
        else:
            self._remaining += seconds
            if self._remaining < 0 and not self.config.allow_overtime:
                self._remaining = 0.0
            self._last_remaining = self._remaining
        self.refresh()

    def set_mode(self, mode: str):
        """What the output shows: one of MODES. Unknown modes are ignored."""
        if mode in MODES:
            self.mode = mode
            self.refresh()

    def send_message(self, text: str):
        self.message = text.strip()
        self.refresh()

    def clear_message(self):
        self.message = ""
        self.refresh()

    # ----- the clock -----------------------------------------------------

    def tick(self):
        """Advance to the current time. Call about ten times a second."""
        self.refresh()

    def refresh(self):
        """Recompute the state now and emit ``state_changed`` (also fires due thresholds)."""
        remaining = self.remaining()
        self._check_thresholds(remaining)

        if remaining <= 0 and self.running and not self.config.allow_overtime:
            self._end_time = None
            self._remaining = 0.0
            remaining = 0.0
            self.emit("running_changed", False)

        state = self._build_state(remaining).to_dict()
        with self._lock:
            self._snapshot = state
        self.emit("state_changed", state)

    # ----- internals -----------------------------------------------------

    @staticmethod
    def _clamp(seconds) -> int:
        return max(0, min(int(seconds), MAX_DURATION))

    def _check_thresholds(self, remaining: float):
        if not self.running:
            return
        for name in alerts.crossed(self._last_remaining, remaining, self.config):
            self.emit("threshold_crossed", name)
        self._last_remaining = remaining

    def _build_state(self, remaining: float) -> TimerState:
        if remaining > 0:
            text = format_seconds(math.ceil(remaining - 1e-6))
        else:
            over = int(-remaining)
            # Overtime shows as negative time, e.g. -00:15.
            text = (MINUS + format_seconds(over)) if over > 0 else format_seconds(0)

        # Flash the display for the first few seconds after hitting zero.
        visible = True
        if self.config.flash_at_zero and remaining <= 0 and -remaining < FLASH_SECONDS:
            visible = (int(-remaining * 2) % 2) == 0

        return TimerState(
            mode=self.mode,
            timer_text=text,
            level=alerts.level_for(remaining, self.config),
            timer_visible=visible,
            remaining=remaining,
            running=self.running,
            overtime=remaining < 0 or (remaining == 0 and self.running),
            clock_text=self.clock.now().strftime("%H:%M:%S"),
            message=self.message,
        )
