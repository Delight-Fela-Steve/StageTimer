from stagetimer.engine import Presets
from stagetimer.engine.presets import COUNT, DEFAULT_PRESETS


def test_bad_values_fall_back_to_defaults(make_timer):
    assert Presets(make_timer(), None).values == DEFAULT_PRESETS
    assert Presets(make_timer(), [1, 2]).values == DEFAULT_PRESETS


def test_load_sets_and_resets_stopped_timer(make_timer, clock):
    timer = make_timer(duration=60)
    presets = Presets(timer)
    timer.jog(30)
    presets.load(2)
    assert timer.duration == DEFAULT_PRESETS[2]
    assert timer.remaining() == DEFAULT_PRESETS[2]


def test_load_while_running_keeps_countdown(make_timer, clock):
    timer = make_timer(duration=60)
    presets = Presets(timer)
    timer.start()
    clock.advance(10)
    presets.load(0)
    assert timer.duration == DEFAULT_PRESETS[0]
    assert timer.remaining() == 50


def test_store_current_duration_and_emit(make_timer, events):
    timer = make_timer(duration=77)
    presets = Presets(timer)
    events.watch(presets, "changed")
    presets.store(4)
    assert presets.get(4) == 77
    assert events.named("changed")[-1][4] == 77
    assert len(presets.values) == COUNT
