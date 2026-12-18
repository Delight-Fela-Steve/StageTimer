"""The running order: named segments ("Opening Prayer 00:10:00") played one after another.

Emits ``changed(segments: list, index: int)`` when the list or the current
segment changes, so the app can save them. The engine itself never writes files.
"""

from .events import EventEmitter

#: Longest segment allowed: 23:59:59.
SCHEDULE_MAX_SECONDS = 23 * 3600 + 59 * 60 + 59


def clean_segments(raw) -> list:
    """Keep well-formed segments only, with names as text and times in range."""
    clean = []
    if not isinstance(raw, list):
        return clean
    for entry in raw:
        if not isinstance(entry, dict):
            continue
        try:
            seconds = int(entry.get("seconds", 0))
        except (TypeError, ValueError):
            continue
        name = str(entry.get("name") or "").strip() or "Untitled"
        clean.append({"name": name, "seconds": max(0, min(seconds, SCHEDULE_MAX_SECONDS))})
    return clean


def clean_index(index, segments) -> int:
    """A valid segment index for ``segments``, or -1 for none."""
    try:
        index = int(index)
    except (TypeError, ValueError):
        return -1
    return max(-1, min(index, len(segments) - 1))


class Schedule(EventEmitter):
    """A list of ``{"name": str, "seconds": int}`` segments and which one is current (-1: none)."""

    def __init__(self, timer, segments=None, index: int = -1):
        super().__init__()
        self.timer = timer
        self.segments = clean_segments(segments or [])
        self.index = clean_index(index, self.segments)

    @property
    def current(self):
        """The current segment dict, or None."""
        return self.segments[self.index] if 0 <= self.index < len(self.segments) else None

    def has_previous(self) -> bool:
        return self.index > 0

    def has_next(self) -> bool:
        return self.index < len(self.segments) - 1

    def set_segments(self, segments, index: int = None):
        """Replace the list (after editing). ``index`` defaults to keeping the current one."""
        self.segments = clean_segments(segments)
        self.index = clean_index(self.index if index is None else index, self.segments)
        self._changed()

    def start(self, index: int):
        """Make segment ``index`` current, load its time and start the countdown.

        Returns the segment, or None if ``index`` is out of range.
        """
        if not 0 <= index < len(self.segments):
            return None
        self.index = index
        segment = self.segments[index]
        self.timer.set_duration(segment["seconds"])
        self.timer.reset()
        self.timer.start()
        self._changed()
        return segment

    def next(self):
        return self.start(self.index + 1)

    def previous(self):
        return self.start(self.index - 1)

    def _changed(self):
        self.emit("changed", [dict(s) for s in self.segments], self.index)
