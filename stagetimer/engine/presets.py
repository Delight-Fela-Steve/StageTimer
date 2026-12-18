"""Preset durations: nine slots the operator can load with one click.

Emits ``changed(values: list)`` whenever the stored times change, so the app
can save them. The engine itself never writes files.
"""

from .events import EventEmitter

COUNT = 9
DEFAULT_PRESETS = [m * 60 for m in (5, 10, 15, 20, 25, 30, 35, 40, 45)]


class Presets(EventEmitter):
    def __init__(self, timer, values=None):
        super().__init__()
        self.timer = timer
        self.values = self._clean(values)

    @staticmethod
    def _clean(values) -> list:
        if not isinstance(values, list) or len(values) != COUNT:
            return list(DEFAULT_PRESETS)
        try:
            return [max(0, int(v)) for v in values]
        except (TypeError, ValueError):
            return list(DEFAULT_PRESETS)

    def get(self, index: int) -> int:
        return self.values[index]

    def set_all(self, values):
        """Replace every slot at once (for example after editing them)."""
        self.values = self._clean(list(values))
        self.emit("changed", list(self.values))

    def store(self, index: int, seconds: int = None):
        """Save ``seconds`` (default: the timer's current duration) in slot ``index``."""
        values = list(self.values)
        values[index] = self.timer.duration if seconds is None else max(0, int(seconds))
        self.set_all(values)

    def load(self, index: int):
        """Set the timer to slot ``index``. A stopped timer also resets to it."""
        self.timer.set_duration(self.values[index])
        if not self.timer.running:
            self.timer.reset()
