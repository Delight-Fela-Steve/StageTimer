"""Presets: nine buttons that load a duration.

Press Edit to change the presets: each button turns into a time field (click
hours, minutes or seconds and use the arrows or the mouse wheel). Save stores
them in ``ctx.presets`` (the app saves them to the settings file), Cancel
throws the changes away. Ctrl-clicking a preset outside edit mode stores the
current duration in it.
"""

from PySide6.QtCore import Qt
from PySide6.QtGui import QFontMetrics
from PySide6.QtWidgets import (
    QApplication,
    QGridLayout,
    QHBoxLayout,
    QPushButton,
    QSizePolicy,
    QStackedWidget,
    QWidget,
)

from ....engine import format_seconds
from ....engine.presets import COUNT
from ...theme import ui_font
from ...widgets.glass import Card, TimeField
from . import register
from .base import Section

FONT_PX = 20  # matches QPushButton#preset in the theme
MIN_FONT_PX = 9


class PresetGrid(QWidget):
    """3x3 preset buttons whose text shrinks so every time fits its button."""

    def __init__(self):
        super().__init__()
        self.buttons = []
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(10)
        self._px = FONT_PX

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.fit()

    def fit(self):
        if not self.buttons:
            return
        roomy = self.width() >= 260 and self.height() >= 120
        self.grid.setSpacing(10 if roomy else 4)
        gap = self.grid.spacing()
        room_w = (self.width() - 2 * gap) / 3 - 8 - 2  # 4 px padding each side and the border
        room_h = (self.height() - 2 * gap) / 3 - 4  # tight: 1 px padding and the border
        full = QFontMetrics(ui_font(FONT_PX))
        widest = max(full.horizontalAdvance(b.text()) for b in self.buttons) or 1
        px = min(FONT_PX, int(FONT_PX * room_w / widest), int(room_h / 1.25))
        px = max(MIN_FONT_PX, px)
        if px != self._px:
            self._px = px
            for b in self.buttons:
                # The button's own sheet only adds to the theme's #preset rule.
                b.setStyleSheet("" if px == FONT_PX else f"font-size: {px}px; padding: 1px 4px;")


@register
class PresetsSection(Section):
    id = "presets"
    title = "Presets"
    description = "Click to load a duration. Press Edit to change them"
    default_size = (8, 6)
    min_size = (6, 4)

    def build(self):
        self.editing = False
        self.cancel_btn = QPushButton("Cancel")
        self.edit_btn = QPushButton("Edit")
        corner = QWidget()
        corner_row = QHBoxLayout(corner)
        corner_row.setContentsMargins(0, 0, 0, 0)
        corner_row.setSpacing(6)
        for b in (self.cancel_btn, self.edit_btn):
            b.setObjectName("corner")
            b.setFocusPolicy(Qt.NoFocus)
            corner_row.addWidget(b)
        self.cancel_btn.setToolTip("Discard your changes")
        self.cancel_btn.clicked.connect(lambda: self._set_editing(False))
        self.edit_btn.clicked.connect(self._toggle_edit)
        card = Card(self.title, corner)

        # Page 0: the buttons. Page 1: one time field per preset.
        self.pages = QStackedWidget()
        buttons_page = self.buttons_page = PresetGrid()
        grid = buttons_page.grid
        self.buttons = buttons_page.buttons
        for i in range(COUNT):
            b = QPushButton()
            b.setObjectName("preset")
            b.setFocusPolicy(Qt.NoFocus)
            b.setMinimumHeight(14)
            b.setMinimumWidth(10)
            b.setMaximumHeight(72)
            b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            b.setToolTip("Click to load. Ctrl-click to save the current duration here.")
            b.clicked.connect(lambda _=False, idx=i: self._clicked(idx))
            grid.addWidget(b, i // 3, i % 3)
            self.buttons.append(b)

        fields_page = QWidget()
        fgrid = QGridLayout(fields_page)
        fgrid.setContentsMargins(0, 0, 0, 0)
        fgrid.setSpacing(8)
        self.fields = []
        for i in range(COUNT):
            f = TimeField()
            f.set_editing(True)
            fgrid.addWidget(f, i // 3, i % 3, Qt.AlignCenter)
            self.fields.append(f)

        self.pages.addWidget(buttons_page)
        self.pages.addWidget(fields_page)
        card.body.addWidget(self.pages, 1)
        self._refresh()
        self._set_editing(False)
        return card

    def _refresh(self):
        for b, secs in zip(self.buttons, self.ctx.presets.values):
            b.setText(format_seconds(secs))
        self.buttons_page.fit()

    # ----- edit mode -----------------------------------------------------

    def _toggle_edit(self):
        if self.editing:
            self._save()
        self._set_editing(not self.editing)

    def _set_editing(self, on: bool):
        self.editing = on
        if on:
            for f, secs in zip(self.fields, self.ctx.presets.values):
                f.set_seconds(secs)
        self.pages.setCurrentIndex(1 if on else 0)
        self.cancel_btn.setVisible(on)
        self.edit_btn.setText("Save" if on else "Edit")
        self.edit_btn.setToolTip("Save the presets" if on else "Change the preset times")

    def _save(self):
        self.ctx.presets.set_all(f.seconds() for f in self.fields)
        self._refresh()
        self.ctx.status("Presets saved")

    # ----- use -----------------------------------------------------------

    def _clicked(self, idx: int):
        if QApplication.keyboardModifiers() & Qt.ControlModifier:
            self.ctx.presets.store(idx)  # the current duration
            self._refresh()
            self.ctx.status(f"Preset {idx + 1} saved")
            return
        self.ctx.presets.load(idx)
