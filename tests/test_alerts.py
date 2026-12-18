from stagetimer.engine import TimerConfig, level_for
from stagetimer.engine.alerts import crossed

CONFIG = TimerConfig(warn_seconds=120, danger_seconds=30)


def test_levels():
    assert level_for(500, CONFIG) == "normal"
    assert level_for(120, CONFIG) == "warn"
    assert level_for(31, CONFIG) == "warn"
    assert level_for(30, CONFIG) == "danger"
    assert level_for(0, CONFIG) == "danger"
    assert level_for(-5, CONFIG) == "danger"


def test_crossings_in_order():
    assert crossed(200, 100, CONFIG) == ["warn"]
    assert crossed(200, -1, CONFIG) == ["warn", "danger", "zero"]
    assert crossed(100, 90, CONFIG) == []


def test_crossing_lands_exactly_on_point():
    assert crossed(121, 120, CONFIG) == ["warn"]
    assert crossed(120, 119, CONFIG) == []
