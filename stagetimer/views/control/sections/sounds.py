"""Sounds: enable alert tones, test them and stop playback."""

from ...widgets.glass import Card
from ...widgets.timer_controls import SoundControls
from . import register
from .base import Section


@register
class SoundsSection(Section):
    id = "sounds"
    title = "Sounds"
    description = "Alert tones at the amber point, red point and zero"
    default_size = (5, 3)
    min_size = (4, 3)

    def build(self):
        card = Card("Sound")
        card.body.addWidget(SoundControls(self.ctx))
        card.body.addStretch(1)
        return card
