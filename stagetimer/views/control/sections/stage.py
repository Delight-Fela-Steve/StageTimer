"""Timer stage: the countdown and its main controls together in one card.

Time remaining with its status pill, Reset and Play / Pause as round buttons,
and the four Jog buttons underneath, as in the operator window design.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout

from ...widgets.glass import Card
from ...widgets.timer_controls import STEPS, JogGrid, RemainingView, jog_button, play_button, reset_button
from . import register
from .base import Section


class StageCard(Card):
    """Card that scales the round buttons with its height."""

    def __init__(self):
        super().__init__(margins=(40, 0, 40, 0), spacing=0)
        self.play = None
        self.reset = None
        self.jog_buttons = []

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.play is None:
            return
        # Play circle about 14% of the card height (plus room for its glow),
        # reset circle three quarters of that, jog buttons a little shorter.
        h = self.height()
        side_margin = 40 if self.width() >= 360 else 16
        if self.body.contentsMargins().left() != side_margin:
            self.body.setContentsMargins(side_margin, 0, side_margin, 0)
        circle = max(56, min(200, int(h * 0.14)))
        side = int(circle / 0.66)
        self.play.setFixedSize(side, side)
        small = int(circle * 0.75)
        self.reset.setFixedSize(small + 8, small + 8)
        for b in self.jog_buttons:
            b.setFixedHeight(max(44, min(80, int(h * 0.075))))


@register
class StageSection(Section):
    id = "timer_stage"
    title = "Timer stage"
    description = "Time remaining, Reset, Play / Pause and Jog together in one card"
    default_size = (11, 14)
    min_size = (7, 9)

    def build(self):
        card = self.card = StageCard()
        self.view = RemainingView(self.ctx, pill_row=False)

        card.play = self.play = play_button(self.ctx, diameter=0.66)
        card.reset = reset_button(self.ctx, diameter=0.96)
        buttons = QHBoxLayout()
        buttons.setSpacing(4)
        buttons.addStretch(1)
        buttons.addWidget(card.reset, 0, Qt.AlignVCenter)
        buttons.addWidget(self.play, 0, Qt.AlignVCenter)
        buttons.addStretch(1)

        card.jog_buttons = [jog_button(self.ctx, m) for m in STEPS]
        jog = JogGrid(card.jog_buttons, wide_only=True)
        self.view.label.fill = 0.96

        card.body.addStretch(3)
        card.body.addWidget(self.view, 12)
        card.body.addSpacing(18)
        card.body.addLayout(RemainingView.centred(self.view.pill))
        card.body.addStretch(2)
        card.body.addLayout(buttons)
        card.body.addSpacing(10)
        card.body.addWidget(jog)
        card.body.addStretch(4)
        return card

    def on_state(self, state):
        self.view.on_state(state)

    def on_running(self, running):
        self.play.set_kind("pause" if running else "play")

