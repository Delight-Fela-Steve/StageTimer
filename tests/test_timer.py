from stagetimer.engine import MAX_DURATION, MINUS, TimerConfig


def test_starts_stopped_at_duration(make_timer):
    timer = make_timer(duration=300)
    state = timer.snapshot()
    assert not timer.running
    assert state["timer_text"] == "05:00"
    assert state["level"] == "normal"
    assert state["mode"] == "timer"


def test_counts_down_while_running(make_timer, clock):
    timer = make_timer(duration=300)
    timer.start()
    clock.advance(10)
    timer.tick()
    assert timer.snapshot()["timer_text"] == "04:50"
    assert timer.remaining() == 290


def test_pause_freezes_time(make_timer, clock):
    timer = make_timer(duration=300)
    timer.start()
    clock.advance(10)
    timer.pause()
    clock.advance(100)
    timer.tick()
    assert timer.remaining() == 290
    assert not timer.running


def test_toggle(make_timer):
    timer = make_timer()
    timer.toggle()
    assert timer.running
    timer.toggle()
    assert not timer.running


def test_reset_goes_back_to_duration(make_timer, clock, events):
    timer = make_timer(duration=300)
    events.watch(timer, "running_changed")
    timer.start()
    clock.advance(42)
    timer.reset()
    assert timer.remaining() == 300
    assert events.named("running_changed") == [True, False]


def test_set_duration_clamps_and_emits(make_timer, events):
    timer = make_timer()
    events.watch(timer, "duration_changed")
    timer.set_duration(10**9)
    timer.set_duration(-5)
    assert events.named("duration_changed") == [MAX_DURATION, 0]


def test_set_duration_while_running_keeps_countdown(make_timer, clock):
    timer = make_timer(duration=300)
    timer.start()
    clock.advance(10)
    timer.set_duration(60)
    assert timer.duration == 60
    assert timer.remaining() == 290


def test_jog_while_stopped_and_running(make_timer, clock):
    timer = make_timer(duration=300)
    timer.jog(60)
    assert timer.remaining() == 360
    timer.start()
    clock.advance(10)
    timer.jog(-60)
    assert timer.remaining() == 290


def test_jog_below_zero_without_overtime_stops_at_zero(make_timer):
    timer = make_timer(duration=30, allow_overtime=False)
    timer.jog(-60)
    assert timer.remaining() == 0


def test_overtime_shows_negative_time(make_timer, clock):
    timer = make_timer(duration=10, allow_overtime=True)
    timer.start()
    clock.advance(25)
    timer.tick()
    state = timer.snapshot()
    assert timer.running
    assert state["overtime"]
    assert state["level"] == "danger"
    assert state["timer_text"] == MINUS + "00:15"


def test_no_overtime_stops_at_zero(make_timer, clock, events):
    timer = make_timer(duration=10, allow_overtime=False)
    events.watch(timer, "running_changed")
    timer.start()
    clock.advance(25)
    timer.tick()
    assert not timer.running
    assert timer.remaining() == 0
    assert events.named("running_changed") == [True, False]
    timer.start()  # nothing left to run
    assert not timer.running


def test_thresholds_fire_once_each(make_timer, clock, events):
    timer = make_timer(duration=150, warn_seconds=120, danger_seconds=30)
    events.watch(timer, "threshold_crossed")
    timer.start()
    for _ in range(170):
        clock.advance(1)
        timer.tick()
    assert events.named("threshold_crossed") == ["warn", "danger", "zero"]


def test_jog_back_above_threshold_does_not_refire(make_timer, clock, events):
    timer = make_timer(duration=125, warn_seconds=120)
    events.watch(timer, "threshold_crossed")
    timer.start()
    clock.advance(10)
    timer.tick()
    timer.jog(60)  # back above the warn point
    clock.advance(1)
    timer.tick()
    assert events.named("threshold_crossed") == ["warn"]


def test_no_thresholds_while_stopped(make_timer, events):
    timer = make_timer(duration=200)
    events.watch(timer, "threshold_crossed")
    timer.set_duration(10)
    assert events.named("threshold_crossed") == []


def test_flash_after_zero(make_timer, clock):
    timer = make_timer(duration=1, flash_at_zero=True)
    timer.start()
    clock.advance(1.75)  # 0.75 s over: second half-second, hidden
    timer.tick()
    assert timer.snapshot()["timer_visible"] is False
    clock.advance(0.5)  # 1.25 s over: visible again
    timer.tick()
    assert timer.snapshot()["timer_visible"] is True
    clock.advance(20)  # past the flash window
    timer.tick()
    assert timer.snapshot()["timer_visible"] is True


def test_no_flash_when_disabled(make_timer, clock):
    timer = make_timer(duration=1, flash_at_zero=False)
    timer.start()
    clock.advance(1.75)
    timer.tick()
    assert timer.snapshot()["timer_visible"] is True


def test_configure_takes_effect_at_once(make_timer):
    timer = make_timer(duration=300)
    assert timer.snapshot()["level"] == "normal"
    timer.configure(TimerConfig(warn_seconds=400))
    assert timer.snapshot()["level"] == "warn"


def test_mode_and_message(make_timer, events):
    timer = make_timer()
    timer.set_mode("clock")
    timer.set_mode("nonsense")
    timer.send_message("  Wrap up  ")
    state = timer.snapshot()
    assert state["mode"] == "clock"
    assert state["message"] == "Wrap up"
    timer.clear_message()
    assert timer.snapshot()["message"] == ""


def test_state_changed_carries_snapshot(make_timer, events):
    timer = make_timer()
    events.watch(timer, "state_changed")
    timer.tick()
    assert events.named("state_changed")[-1] == timer.snapshot()


def test_off_unsubscribes(make_timer):
    timer = make_timer()
    calls = []
    listener = timer.on("state_changed", calls.append)
    timer.off("state_changed", listener)
    timer.tick()
    assert calls == []
