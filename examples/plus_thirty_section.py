"""Example custom section: a button that adds thirty seconds.

To try it, copy this file into ``stagetimer/views/control/sections/`` and
restart the app. "+30 s" then appears in the layout editor (Options >
Settings... > Customize layouts...), ready to drag onto the grid.

The relative imports below are written for that folder, so this file does
not run from ``examples/``.
"""

from PySide6.QtWidgets import QPushButton, QSizePolicy

from ...widgets.glass import Card
from . import register
from .base import Section


@register
class PlusThirtySection(Section):
    id = "plus_thirty"            # stable key saved in layouts; never change it
    title = "+30 s"               # name shown in the layout editor
    description = "Add thirty seconds, even while running"
    default_size = (4, 3)         # grid cells (width, height) when dropped
    min_size = (3, 2)             # smallest size the editor allows

    def build(self):
        self.button = QPushButton("+30 s")
        self.button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.button.clicked.connect(lambda: self.ctx.engine.jog(30))
        card = Card(self.title)   # glass panel like the other sections
        card.body.addWidget(self.button)
        return card

    def on_state(self, state):
        # Optional hook, called about ten times a second with the engine state.
        self.button.setEnabled(state["mode"] == "timer")
