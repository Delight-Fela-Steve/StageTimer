from stagetimer.engine import SCHEDULE_MAX_SECONDS, Schedule, clean_segments

SEGMENTS = [
    {"name": "Opening", "seconds": 60},
    {"name": "Talk", "seconds": 600},
    {"name": "Close", "seconds": 120},
]


def test_clean_segments():
    raw = [
        {"name": "  Ok ", "seconds": "30"},
        {"name": "", "seconds": 10},
        {"name": "Too long", "seconds": 10**9},
        {"name": "Bad", "seconds": "abc"},
        "not a dict",
    ]
    assert clean_segments(raw) == [
        {"name": "Ok", "seconds": 30},
        {"name": "Untitled", "seconds": 10},
        {"name": "Too long", "seconds": SCHEDULE_MAX_SECONDS},
    ]
    assert clean_segments("nope") == []


def test_start_loads_and_runs(make_timer, events):
    timer = make_timer()
    schedule = Schedule(timer, SEGMENTS)
    events.watch(schedule, "changed")
    segment = schedule.start(1)
    assert segment["name"] == "Talk"
    assert timer.running and timer.duration == 600 and timer.remaining() == 600
    assert schedule.index == 1
    assert events.log[-1][0] == "changed"


def test_next_and_previous(make_timer):
    schedule = Schedule(make_timer(), SEGMENTS)
    assert schedule.current is None
    assert schedule.next()["name"] == "Opening"
    assert schedule.next()["name"] == "Talk"
    assert schedule.previous()["name"] == "Opening"
    assert not schedule.has_previous()
    assert schedule.has_next()


def test_out_of_range_does_nothing(make_timer):
    timer = make_timer()
    schedule = Schedule(timer, SEGMENTS, index=2)
    assert schedule.next() is None
    assert schedule.index == 2
    assert not timer.running


def test_index_is_clamped(make_timer):
    assert Schedule(make_timer(), SEGMENTS, index=99).index == 2
    assert Schedule(make_timer(), SEGMENTS, index="x").index == -1
    assert Schedule(make_timer(), [], index=3).index == -1


def test_set_segments_keeps_index_in_range(make_timer):
    schedule = Schedule(make_timer(), SEGMENTS, index=2)
    schedule.set_segments(SEGMENTS[:1])
    assert schedule.index == 0
    schedule.set_segments(SEGMENTS, index=-1)
    assert schedule.index == -1
