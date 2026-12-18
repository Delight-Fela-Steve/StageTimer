from stagetimer.engine import format_seconds, short_time


def test_minutes_and_seconds():
    assert format_seconds(0) == "00:00"
    assert format_seconds(5) == "00:05"
    assert format_seconds(15 * 60) == "15:00"


def test_hours():
    assert format_seconds(3600) == "1:00:00"
    assert format_seconds(3600 + 61) == "1:01:01"


def test_negative_counts_as_zero():
    assert format_seconds(-10) == "00:00"


def test_short_time():
    assert short_time(120) == "2:00"
    assert short_time(30) == "0:30"
    assert short_time(3725) == "1:02:05"
