"""Sidebar: app name, Output and Sound controls, Options, About and the web view address."""

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QLabel, QPushButton, QSizePolicy, QSpacerItem

from .... import APP_NAME
from ...widgets.glass import Card
from ...widgets.labels import FitWidthLabel
from ...widgets.timer_controls import ModeButtons, SoundControls
from ...theme import caps_font
from . import register
from .base import Section


def _caption(text: str) -> QLabel:
    lbl = QLabel(text)
    lbl.setObjectName("cardTitle")
    lbl.setFont(caps_font(14, QFont.Medium, 2.4))
    return lbl


class SidebarCard(Card):
    """Sidebar card whose gaps and buttons tighten up when the window is short."""

    SHORT_HEIGHT = 560

    def __init__(self):
        super().__init__(margins=(24, 32, 24, 24), spacing=0)
        self.gaps = []  # (spacer, roomy px, short px)
        self.buttons = ()
        self.short = None

    def gap(self, roomy: int, short: int):
        spacer = QSpacerItem(0, roomy, QSizePolicy.Minimum, QSizePolicy.Fixed)
        self.body.addItem(spacer)
        self.gaps.append((spacer, roomy, short))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        short = self.height() < self.SHORT_HEIGHT
        if short == self.short:
            return
        self.short = short
        for spacer, roomy, small in self.gaps:
            spacer.changeSize(0, small if short else roomy, QSizePolicy.Minimum, QSizePolicy.Fixed)
        for b in self.buttons:
            b.setMinimumHeight(36 if short else 44)
        self.body.invalidate()


@register
class SidebarSection(Section):
    id = "sidebar"
    title = "Sidebar"
    description = "App name, Output, Sound, Options, About and the web view address in one column"
    default_size = (5, 16)
    min_size = (4, 11)
    hosts_menu = True

    def build(self):
        card = self.card = SidebarCard()
        brand = FitWidthLabel(APP_NAME, 24, QFont.Bold)
        brand.setObjectName("brand")
        sub = FitWidthLabel("Operator control", 16)
        sub.setObjectName("brandSub")
        self.modes = ModeButtons(self.ctx, spacing=12)

        card.body.addWidget(brand)
        card.body.addWidget(sub)
        card.gap(22, 12)
        card.body.addWidget(_caption("Output"))
        card.gap(12, 6)
        card.body.addWidget(self.modes, 4)
        card.gap(22, 12)
        card.body.addWidget(_caption("Sound"))
        card.gap(12, 6)
        card.body.addWidget(SoundControls(self.ctx))
        card.gap(16, 8)
        card.body.addStretch(3)

        shell = self.ctx.shell
        options = QPushButton("Options")
        about = QPushButton("About")
        card.buttons = (options, about)
        for b in (options, about):
            b.setFocusPolicy(Qt.NoFocus)
            b.setMinimumHeight(44)
            b.setMaximumHeight(56)
            card.body.addWidget(b, 1)
            card.gap(10, 6)
        web = FitWidthLabel("", 14, minimum=9, by_word=True)
        web.setObjectName("webLabel")
        web.setWordWrap(True)
        web.setTextInteractionFlags(Qt.TextSelectableByMouse)
        card.gap(4, 2)
        card.body.addWidget(web)
        if shell is not None:
            options.clicked.connect(lambda: shell.show_options(options))
            about.clicked.connect(shell.show_about)
            shell.add_status_label(web)
        return card

    def on_state(self, state):
        self.modes.on_state(state)
