"""Registry of control window sections.

Every module in this package (except ones whose name starts with "_") is
imported on first use, so a new section only needs a new file with a
``@register``-decorated :class:`~stagetimer.views.control.sections.base.Section` subclass.
See ``base.py`` for how to write one.
"""

import importlib
import pkgutil

from .base import Section, SectionContext

__all__ = ["Section", "SectionContext", "register", "all_sections", "get"]

_REGISTRY: dict = {}
_loaded = False


def register(cls):
    """Class decorator that makes a section available to layouts."""
    if not cls.id:
        raise ValueError(f"{cls.__name__} has no id")
    existing = _REGISTRY.get(cls.id)
    if existing is not None and existing is not cls:
        raise ValueError(f"Section id {cls.id!r} is used by both {existing.__name__} and {cls.__name__}")
    _REGISTRY[cls.id] = cls
    return cls


def _discover():
    global _loaded
    if _loaded:
        return
    _loaded = True
    for info in pkgutil.iter_modules(__path__):
        if info.name.startswith("_") or info.name == "base":
            continue
        importlib.import_module(f"{__name__}.{info.name}")


def all_sections() -> dict:
    """All registered sections, keyed by id."""
    _discover()
    return dict(_REGISTRY)


def get(section_id: str):
    """The section class for an id, or None if it is not installed."""
    _discover()
    return _REGISTRY.get(section_id)
