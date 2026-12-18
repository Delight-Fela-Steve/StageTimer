"""Alert sounds. Tones are generated once as WAV files, so no assets ship with the app."""

import math
import struct
import wave
from pathlib import Path

from PySide6.QtCore import QObject, QUrl

try:
    from PySide6.QtMultimedia import QSoundEffect
except ImportError:  # QtMultimedia missing: sounds silently disabled
    QSoundEffect = None

from .settings import settings_dir

RATE = 44100

# name -> list of (frequency Hz, duration s); frequency 0 is silence
PATTERNS = {
    "warn": [(880, 0.25)],
    "danger": [(988, 0.18), (0, 0.08), (988, 0.18)],
    "zero": [(784, 0.25), (0, 0.05), (988, 0.25), (0, 0.05), (1175, 0.6)],
}


def _write_tone(path: Path, pattern):
    frames = bytearray()
    for freq, dur in pattern:
        n = int(RATE * dur)
        fade = int(RATE * 0.01)
        for i in range(n):
            if freq == 0:
                sample = 0.0
            else:
                env = min(1.0, i / fade, (n - i) / fade) if fade else 1.0
                sample = 0.6 * env * math.sin(2 * math.pi * freq * i / RATE)
            frames += struct.pack("<h", int(sample * 32767))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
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
        for name, pattern in PATTERNS.items():
            path = folder / f"{name}.wav"
            if not path.exists():
                _write_tone(path, pattern)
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
