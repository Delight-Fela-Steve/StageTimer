"""Warning levels and threshold crossings.

A *level* says how close the countdown is to zero: ``"normal"``, ``"warn"``
(amber) or ``"danger"`` (red, including zero and overtime). Views pick the
colours; the engine only says which level applies.

A *threshold* is a point the running countdown crosses: ``"warn"``,
``"danger"`` or ``"zero"``. Each one fires once per crossing (used for sounds).
"""

from .config import TimerConfig

LEVEL_NORMAL = "normal"
LEVEL_WARN = "warn"
LEVEL_DANGER = "danger"
LEVELS = (LEVEL_NORMAL, LEVEL_WARN, LEVEL_DANGER)


def level_for(remaining: float, config: TimerConfig) -> str:
    """The warning level for this many seconds remaining."""
    if remaining <= 0 or remaining <= config.danger_seconds:
        return LEVEL_DANGER
    if remaining <= config.warn_seconds:
        return LEVEL_WARN
    return LEVEL_NORMAL


def crossed(previous: float, remaining: float, config: TimerConfig) -> list:
    """Threshold names passed while going from ``previous`` down to ``remaining``, in order."""
    points = (
        ("warn", config.warn_seconds),
        ("danger", config.danger_seconds),
        ("zero", 0),
    )
    return [name for name, point in points if previous > point >= remaining]
