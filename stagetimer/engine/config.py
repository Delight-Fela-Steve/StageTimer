"""Timer behaviour settings that the engine needs (and nothing else)."""

from dataclasses import dataclass

#: Longest duration the timer accepts: 99:59:59.
MAX_DURATION = 99 * 3600 + 59 * 60 + 59
#: How long the display flashes after reaching zero, in seconds.
FLASH_SECONDS = 10


@dataclass
class TimerConfig:
    """How the countdown behaves.

    Attributes:
        warn_seconds: at or below this the timer turns amber ("warn" level).
        danger_seconds: at or below this the timer turns red ("danger" level).
        allow_overtime: keep counting into negative time after zero, instead of stopping.
        flash_at_zero: blink the display for the first FLASH_SECONDS after zero.
    """

    warn_seconds: int = 120
    danger_seconds: int = 30
    allow_overtime: bool = True
    flash_at_zero: bool = True

    @classmethod
    def from_mapping(cls, data) -> "TimerConfig":
        """Build from any dict-like object with the same keys (for example the settings)."""
        return cls(
            warn_seconds=int(data["warn_seconds"]),
            danger_seconds=int(data["danger_seconds"]),
            allow_overtime=bool(data["allow_overtime"]),
            flash_at_zero=bool(data["flash_at_zero"]),
        )
