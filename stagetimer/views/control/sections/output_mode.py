"""Output: choose what the output screen shows."""

from ...widgets.glass import Card
from ...widgets.timer_controls import ModeButtons
from . import register
from .base import Section


@register
class OutputModeSection(Section):
    id = "output_mode"
    title = "Output"
    description = "Timer, Clock, Black or Test pattern on the output screen"
    default_size = (5, 8)
    min_size = (3, 5)

    def build(self):
        card = Card(self.title)
        self.modes = ModeButtons(self.ctx)
        card.body.addWidget(self.modes, 1)
        return card

    def on_state(self, state):
        self.modes.on_state(state)
