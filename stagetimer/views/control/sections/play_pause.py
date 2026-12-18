"""Play / Pause: large round start/pause toggle (keyboard: Space)."""

from PySide6.QtWidgets import QSizePolicy

from ...widgets.glass import Card
from ...widgets.timer_controls import play_button
from . import register
from .base import Section


@register
class PlayPauseSection(Section):
    id = "play_pause"
    title = "Play / Pause"
    description = "Start or pause the countdown (Space)"
    default_size = (6, 4)
    min_size = (2, 2)

    def build(self):
        card = Card(margins=(8, 8, 8, 8))
        self.button = play_button(self.ctx)
        self.button.setMinimumSize(60, 60)
        self.button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        card.body.addWidget(self.button)
        return card

    def on_running(self, running):
        self.button.set_kind("pause" if running else "play")
