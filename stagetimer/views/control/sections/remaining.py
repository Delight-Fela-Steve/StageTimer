"""Time Remaining: large live countdown readout with a status pill."""

from ...widgets.glass import Card
from ...widgets.timer_controls import RemainingView
from . import register
from .base import Section


@register
class RemainingSection(Section):
    id = "remaining"
    title = "Time remaining"
    description = "Live countdown, coloured by the warning thresholds"
    default_size = (11, 9)
    min_size = (4, 3)

    def build(self):
        card = Card(margins=(24, 28, 24, 24))
        self.view = RemainingView(self.ctx)
        card.body.addWidget(self.view)
        return card

    def on_state(self, state):
        self.view.on_state(state)
