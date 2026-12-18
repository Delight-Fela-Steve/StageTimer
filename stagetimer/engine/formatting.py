"""Turning seconds into the text shown on screen."""

MINUS = chr(0x2212)  # typographic minus sign: same width as "+" and matches digit height


def format_seconds(total: int) -> str:
    """Format whole seconds as MM:SS, or H:MM:SS once past an hour. Negative counts as 0."""
    total = max(0, int(total))
    hours, rem = divmod(total, 3600)
    minutes, seconds = divmod(rem, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{seconds:02d}"
    return f"{minutes:02d}:{seconds:02d}"


def short_time(seconds: int) -> str:
    """M:SS (or H:MM:SS) without a leading zero, as in "Under 2:00"."""
    seconds = max(0, int(seconds))
    hours, rem = divmod(seconds, 3600)
    minutes, secs = divmod(rem, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}" if hours else f"{minutes}:{secs:02d}"
