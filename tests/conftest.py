"""Shared test fixtures. The engine is pure Python, so these tests need no Qt."""

import pytest

from stagetimer.engine import FakeClock, Timer, TimerConfig


@pytest.fixture
def clock():
    return FakeClock()


@pytest.fixture
def make_timer(clock):
    """Factory: ``make_timer(duration=60, warn_seconds=..., ...)`` on the fake clock."""

    def make(duration=60, **config):
        return Timer(TimerConfig(**config), duration=duration, clock=clock)

    return make


@pytest.fixture
def events():
    """Records engine events: ``events.watch(timer)``, then ``events.log`` is a list of (name, arg)."""

    class Recorder:
        def __init__(self):
            self.log = []

        def watch(self, emitter, *names):
            for name in names:
                emitter.on(name, lambda arg=None, *rest, n=name: self.log.append((n, arg)))
            return self

        def named(self, name):
            return [arg for n, arg in self.log if n == name]

    return Recorder()
