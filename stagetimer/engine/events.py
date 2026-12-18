"""A tiny publish / subscribe helper, so the engine can announce changes without Qt."""


class EventEmitter:
    """Keeps a list of listeners per event name and calls them on :meth:`emit`.

    Example::

        timer.on("running_changed", lambda running: print("running:", running))
    """

    def __init__(self):
        self._listeners = {}

    def on(self, event: str, callback):
        """Call ``callback(*args)`` every time ``event`` is emitted. Returns the callback."""
        self._listeners.setdefault(event, []).append(callback)
        return callback

    def off(self, event: str, callback):
        """Stop calling ``callback`` for ``event``. Unknown callbacks are ignored."""
        listeners = self._listeners.get(event, [])
        if callback in listeners:
            listeners.remove(callback)

    def emit(self, event: str, *args):
        # Copy first: a listener may subscribe or unsubscribe while we loop.
        for callback in list(self._listeners.get(event, [])):
            callback(*args)
