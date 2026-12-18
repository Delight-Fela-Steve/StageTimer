"""Reset: back to the set duration (keyboard: R)."""

from PySide6.QtWidgets import QSizePolicy

from ...widgets.glass import Card
from ...widgets.timer_controls import reset_button
from . import register
from .base import Section


@register
class ResetSection(Section):
    id = "reset"
    title = "Reset"
    description = "Back to the set duration (R)"
    default_size = (5, 4)
    min_size = (2, 2)

    def build(self):
        card = Card(margins=(8, 8, 8, 8))
        b = reset_button(self.ctx)
        b.setMinimumSize(60, 60)
        b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        card.body.addWidget(b)
        return card
