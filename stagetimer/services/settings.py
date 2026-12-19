"""Persistent settings stored as JSON in the user's app data folder."""

import json
import os
import sys
from pathlib import Path

from ..engine.presets import COUNT as PRESET_COUNT, DEFAULT_PRESETS
from ..engine.schedule import clean_index, clean_segments

DEFAULTS = {
    "duration": 15 * 60,
    "presets": list(DEFAULT_PRESETS),
    "warn_seconds": 120,
    "danger_seconds": 30,
    "allow_overtime": True,
    "flash_at_zero": True,
    "sounds_enabled": False,
    "web_port": 8181,
    "output_screen": None,  # screen name; None means "first non-primary screen"
    "output_visible": True,
    "layouts": [],  # custom control window layouts (the built-in layouts are not stored)
    # Layout opened at startup: "schedule" (Schedule), "default" (Preset) or a custom id.
    "default_layout": "schedule",
    "schedule": [  # segments for the Schedule section
        {"name": "Opening Prayer", "seconds": 10 * 60},
        {"name": "Praise and Worship", "seconds": 10 * 60},
        {"name": "Confession", "seconds": 10 * 60},
    ],
    "schedule_index": -1,  # current segment; -1 means none loaded yet
}

def settings_dir() -> Path:
    """Folder for the settings file and generated sounds (created if missing).

    Windows: %APPDATA%\\CountdownTimer. macOS: ~/Library/Application Support/CountdownTimer.
    Other systems: $XDG_CONFIG_HOME/CountdownTimer (default ~/.config/CountdownTimer).
    """
    home = Path.home()
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA") or home)
    elif sys.platform == "darwin":
        base = home / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config")
    path = base / "CountdownTimer"
    path.mkdir(parents=True, exist_ok=True)
    return path


class Settings:
    """Dict-like access to the saved settings. Assigning a key saves the file."""

    def __init__(self):
        self.path = settings_dir() / "settings.json"
        self.data = dict(DEFAULTS)
        self.data["presets"] = list(DEFAULTS["presets"])
        self.data["layouts"] = []
        self.data["schedule"] = [dict(s) for s in DEFAULTS["schedule"]]
        self.load()

    def load(self):
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                stored = json.load(f)
            for key in DEFAULTS:
                if key in stored:
                    self.data[key] = stored[key]
            presets = self.data.get("presets")
            if not isinstance(presets, list) or len(presets) != PRESET_COUNT:
                self.data["presets"] = list(DEFAULTS["presets"])
            layouts = self.data.get("layouts")
            if not isinstance(layouts, list):
                layouts = []
            self.data["layouts"] = [
                lay for lay in layouts
                if isinstance(lay, dict) and isinstance(lay.get("id"), str)
                and isinstance(lay.get("items"), list)
            ]
            if "default_layout" not in stored and "active_layout" in stored:
                # Older settings files: keep opening the layout that was last in use.
                self.data["default_layout"] = stored["active_layout"]
            ids = {lay["id"] for lay in self.data["layouts"]} | {"schedule", "default"}
            if self.data.get("default_layout") not in ids:
                self.data["default_layout"] = "schedule"
            self.data["schedule"] = clean_segments(self.data.get("schedule"))
            self.data["schedule_index"] = clean_index(self.data.get("schedule_index", -1), self.data["schedule"])
        except (OSError, ValueError):
            pass

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2)
        except OSError:
            pass

    def __getitem__(self, key):
        return self.data[key]

    def __setitem__(self, key, value):
        self.data[key] = value
        self.save()
