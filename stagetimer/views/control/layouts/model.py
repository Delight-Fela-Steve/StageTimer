"""Control window layouts: which sections go where on a snap grid.

A layout is a plain dict, stored as JSON in the settings file::

    {"id": "3f2a...", "name": "Compact", "items": [
        {"section": "remaining", "x": 0, "y": 0, "w": 12, "h": 8}, ...]}

Positions and sizes are in grid cells. The Built-In layout (id "default") is
not stored; it always reproduces the original operator window. Any layout,
Built-In or custom, can be marked as the default: the one opened at startup.
"""

import copy
import uuid

from .. import sections

GRID_COLS = 24
GRID_ROWS = 16
MAX_CUSTOM = 5
DEFAULT_ID = "default"


def _item(section, x, y, w, h):
    return {"section": section, "x": x, "y": y, "w": w, "h": h}


DEFAULT_LAYOUT = {
    "id": DEFAULT_ID,
    "name": "Built-In",
    "items": [
        # Left: app name, Output, Sound, Options, About and the web view address.
        _item("sidebar", 0, 0, 5, 16),
        # Centre: time remaining, Reset, Play / Pause and Jog in one card.
        _item("timer_stage", 5, 2, 11, 14),
        # Right: time of day as a pill, then presets and the message.
        _item("clock", 18, 0, 6, 2),
        _item("presets", 16, 2, 8, 6),
        _item("message", 16, 8, 8, 8),
    ],
}


def default_layout() -> dict:
    """A copy of the Built-In layout."""
    return copy.deepcopy(DEFAULT_LAYOUT)


def label(layout: dict, default_id: str) -> str:
    """Name for lists, with " (Default)" on the layout opened at startup."""
    return layout["name"] + (" (Default)" if layout["id"] == default_id else "")


def in_bounds(item: dict) -> bool:
    return (
        item["w"] >= 1 and item["h"] >= 1
        and item["x"] >= 0 and item["y"] >= 0
        and item["x"] + item["w"] <= GRID_COLS
        and item["y"] + item["h"] <= GRID_ROWS
    )


def overlaps(a: dict, b: dict) -> bool:
    return not (
        a["x"] + a["w"] <= b["x"] or b["x"] + b["w"] <= a["x"]
        or a["y"] + a["h"] <= b["y"] or b["y"] + b["h"] <= a["y"]
    )


def fits(item: dict, others) -> bool:
    """True if the item is inside the grid and overlaps none of ``others``."""
    return in_bounds(item) and not any(overlaps(item, o) for o in others)


def validate(layout: dict) -> dict:
    """Return a clean copy: known sections only, each once, in bounds, no overlaps."""
    clean = []
    seen = set()
    for raw in layout.get("items", []):
        try:
            item = _item(str(raw["section"]), int(raw["x"]), int(raw["y"]), int(raw["w"]), int(raw["h"]))
        except (KeyError, TypeError, ValueError):
            continue
        if item["section"] in seen or sections.get(item["section"]) is None:
            continue
        if not fits(item, clean):
            continue
        seen.add(item["section"])
        clean.append(item)
    return {
        "id": str(layout.get("id") or uuid.uuid4().hex),
        "name": str(layout.get("name") or "Untitled"),
        "items": clean,
    }


def new_layout(name: str, base: dict) -> dict:
    """A new custom layout with a fresh id, copying the items of ``base``."""
    return {"id": uuid.uuid4().hex, "name": name, "items": copy.deepcopy(base["items"])}


def find(settings, layout_id: str) -> dict:
    """The layout with this id from settings, or the Built-In layout."""
    if layout_id != DEFAULT_ID:
        for lay in settings["layouts"]:
            if lay.get("id") == layout_id:
                return validate(lay)
    return default_layout()
