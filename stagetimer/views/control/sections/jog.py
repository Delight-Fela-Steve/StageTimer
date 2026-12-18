"""Jog: add or remove minutes, even while running."""

from ...widgets.glass import Card
from ...widgets.timer_controls import STEPS, JogGrid, jog_button
from . import register
from .base import Section


@register
class JogSection(Section):
    id = "jog"
    title = "Jog"
    description = "Add or remove 5 or 1 minutes, even while running"
    default_size = (11, 3)
    min_size = (5, 3)

    def build(self):
        card = Card(margins=(20, 16, 20, 16))
        buttons = [jog_button(self.ctx, mins) for mins in STEPS]
        card.body.addWidget(JogGrid(buttons), 1)
        return card
