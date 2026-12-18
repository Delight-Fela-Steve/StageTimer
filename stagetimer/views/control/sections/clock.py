"""Current Time: time-of-day readout."""

from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QHBoxLayout, QLabel

from ...theme import TEXT, caps_font
from ...widgets.glass import Card
from ...widgets.labels import FitLabel
from . import register
from .base import Section


class PillCard(Card):
    """Card whose corners are fully round, so a short one reads as a pill."""

    def resizeEvent(self, event):
        super().resizeEvent(event)
        radius = min(self.height() // 2, 46)
        self.setStyleSheet(f"QFrame#card {{ border-radius: {radius}px; }}")
        # Too narrow for "CURRENT TIME" and a readable time side by side: keep the time.
        caption = getattr(self, "caption", None)
        if caption is not None:
            caption.setVisible(self.width() >= 330)


@register
class ClockSection(Section):
    id = "clock"
    title = "Current time"
    description = "Time of day"
    default_size = (8, 2)
    min_size = (4, 2)

    def build(self):
        card = PillCard(margins=(30, 6, 30, 6))
        card.caption = None
        caption = QLabel("Current time")
        caption.setObjectName("cardTitle")
        caption.setFont(caps_font(14, QFont.Medium, 2.4))
        self.label = FitLabel(datetime.now().strftime("%H:%M:%S"), TEXT, fill=0.7,
                              weight=QFont.Normal, align=Qt.AlignRight | Qt.AlignVCenter, min_height=24)
        row = QHBoxLayout()
        row.setSpacing(16)
        row.addWidget(caption)
        card.caption = caption
        row.addWidget(self.label, 1)
        card.body.addLayout(row, 1)
        return card

    def on_state(self, state):
        self.label.set_text(state["clock_text"])
