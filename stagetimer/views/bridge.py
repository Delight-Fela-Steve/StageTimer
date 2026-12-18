"""Connects the pure-Python engine to Qt.

The engine announces changes through plain callbacks and needs ``tick()`` to
be called regularly. This bridge does both jobs for the Qt views:

- a QTimer calls ``timer.tick()`` every 100 ms on the GUI thread;
- every engine event is re-emitted as a Qt signal of the same name.

Views connect to the bridge's signals, never to the engine directly. Because
they are Qt signals, an engine command issued from another thread (for
example a future web API) still reaches the widgets safely on the GUI thread.
"""

from PySide6.QtCore import QObject, QTimer, Signal

TICK_MS = 100


class EngineBridge(QObject):
    state_changed = Signal(dict)
    threshold_crossed = Signal(str)
    running_changed = Signal(bool)
    duration_changed = Signal(int)

    EVENTS = ("state_changed", "threshold_crossed", "running_changed", "duration_changed")

    def __init__(self, timer, interval_ms: int = TICK_MS, parent=None):
        super().__init__(parent)
        self.timer = timer
        for name in self.EVENTS:
            timer.on(name, getattr(self, name).emit)
        self._ticker = QTimer(self)
        self._ticker.setInterval(interval_ms)
        self._ticker.timeout.connect(timer.tick)
        self._ticker.start()
