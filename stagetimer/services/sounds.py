"""Alert sounds. Tones are generated once as WAV files, so no assets ship with the app.

The files are written in the sample rate and channel count the default audio output
prefers: some audio devices refuse to play other formats through the native Windows
and macOS backends.
"""

import math
import struct
import wave
from pathlib import Path

from PySide6.QtCore import QObject, QUrl

try:
    from PySide6.QtMultimedia import QMediaDevices, QSoundEffect
except ImportError:  # QtMultimedia missing: sounds silently disabled
    QMediaDevices = QSoundEffect = None

from .settings import settings_dir

DEFAULT_FORMAT = (48000, 2)  # (sample rate, channels) when no audio output is known

# name -> list of (frequency Hz, duration s); frequency 0 is silence
PATTERNS = {
    "warn": [(880, 0.25)],
    "danger": [(988, 0.18), (0, 0.08), (988, 0.18)],
    "zero": [(784, 0.25), (0, 0.05), (988, 0.25), (0, 0.05), (1175, 0.6)],
}


def output_format() -> tuple:
    """(sample rate, channels) preferred by the default audio output."""
    if QMediaDevices is None:
        return DEFAULT_FORMAT
    device = QMediaDevices.defaultAudioOutput()
    if device.isNull():
        return DEFAULT_FORMAT
    preferred = device.preferredFormat()
    rate, channels = preferred.sampleRate(), preferred.channelCount()
    if not (8000 <= rate <= 384000) or not (1 <= channels <= 8):
        return DEFAULT_FORMAT
    return rate, channels


def _write_tone(path: Path, pattern, rate: int, channels: int):
    """Write ``pattern`` as 16-bit PCM, the same signal on every channel."""
    frames = bytearray()
    fade = int(rate * 0.01)
    for freq, dur in pattern:
        n = int(rate * dur)
        for i in range(n):
            if freq == 0:
                sample = 0.0
            else:
                env = min(1.0, i / fade, (n - i) / fade) if fade else 1.0
                sample = 0.6 * env * math.sin(2 * math.pi * freq * i / rate)
            frames += struct.pack("<h", int(sample * 32767)) * channels
    with wave.open(str(path), "wb") as w:
        w.setnchannels(channels)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(bytes(frames))


class SoundPlayer(QObject):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.enabled = False
        self._effects = {}
        if QSoundEffect is None:
            return
        folder = settings_dir() / "sounds"
        folder.mkdir(exist_ok=True)
        rate, channels = output_format()
        wanted = {name: folder / f"{name}-{rate}-{channels}ch.wav" for name in PATTERNS}
        for old in folder.glob("*.wav"):  # files made for another device or an older version
            if old not in wanted.values():
                try:
                    old.unlink()
                except OSError:  # in use by another running copy; try again next start
                    pass
        for name, pattern in PATTERNS.items():
            path = wanted[name]
            if not path.exists():
                _write_tone(path, pattern, rate, channels)
            effect = QSoundEffect(self)
            effect.setSource(QUrl.fromLocalFile(str(path)))
            effect.setVolume(0.9)
            self._effects[name] = effect

    def play(self, name: str):
        if not self.enabled:
            return
        effect = self._effects.get(name)
        if effect is not None:
            effect.play()

    def test(self):
        effect = self._effects.get("zero")
        if effect is not None:
            effect.play()

    def kill(self):
        for effect in self._effects.values():
            effect.stop()
