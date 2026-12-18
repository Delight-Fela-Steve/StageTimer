"""Set Duration: hours / minutes / seconds fields you can type into, with steppers."""

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QFont, QFontMetrics, QIntValidator
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QLineEdit, QSizePolicy, QVBoxLayout, QWidget

from ...theme import TEXT, repolish, ui_font
from ...widgets.glass import Card
from ...widgets.icons import IconButton
from ...widgets.labels import fitted_font
from . import register
from .base import Section


class DigitEdit(QLineEdit):
    """Two-digit text box whose font grows with the field. Up/Down keys step the value."""

    def __init__(self, field):
        super().__init__("00")
        self.field = field
        self.setObjectName("digitEdit")
        self.setAlignment(Qt.AlignCenter)
        self.setMaxLength(2)
        self.setValidator(QIntValidator(0, 99, self))
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMinimumHeight(18)
        self.setMinimumWidth(24)
        self._px = 0

    def resizeEvent(self, event):
        super().resizeEvent(event)
        px = fitted_font("00", self.contentsRect(), 0.78, weight=QFont.Normal).pixelSize()
        if px != self._px:
            self._px = px
            # The widget's own style sheet wins over the app-wide font-size for QLineEdit.
            self.setStyleSheet(f"font-size: {px}px;")

    def focusInEvent(self, event):
        super().focusInEvent(event)
        self.field.set_focus_ring(True)
        QTimer.singleShot(0, self.selectAll)  # typing replaces the old value

    def focusOutEvent(self, event):
        super().focusOutEvent(event)
        self.field.set_focus_ring(False)
        self.field.commit()

    def keyPressEvent(self, event):
        key = event.key()
        if key in (Qt.Key_Up, Qt.Key_Down):
            self.field.step(1 if key == Qt.Key_Up else -1)
            self.selectAll()
        elif key in (Qt.Key_Return, Qt.Key_Enter):
            self.field.commit()
            self.selectAll()
        elif key == Qt.Key_Escape:
            self.field.set_value(self.field.value)  # throw away what was typed
            self.window().setFocus()
        else:
            super().keyPressEvent(event)


class DigitField(QWidget):
    """Two-digit value: type it, use the up/down steppers, the arrow keys or the mouse wheel."""

    changed = Signal()

    def __init__(self, title: str, maximum: int):
        super().__init__()
        self.maximum = maximum
        self.value = 0
        self._compact = False
        title_lbl = self.title_lbl = QLabel(title)
        title_lbl.setObjectName("fieldTitle")
        # Digits scale with the field, so a short card still shows them whole.
        self.edit = DigitEdit(self)
        self.edit.setToolTip(f"Type the {title.lower()}, then press Enter or Tab")
        up = IconButton("up", TEXT, scale=0.5)
        down = IconButton("down", TEXT, scale=0.5)
        self.steppers = (up, down)
        for b, delta, tip in ((up, 1, "Increase"), (down, -1, "Decrease")):
            b.setObjectName("stepper")
            b.setMinimumSize(18, 12)
            b.setMaximumSize(26, 26)
            b.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Expanding)
            b.setToolTip(f"{tip} {title.lower()} (or scroll)")
            b.setAutoRepeat(True)
            b.setAutoRepeatDelay(350)
            b.setAutoRepeatInterval(80)
            b.clicked.connect(lambda _=False, d=delta: self.step(d))
        arrows = self.arrows = QVBoxLayout()
        arrows.setSpacing(3)
        arrows.addWidget(up)
        arrows.addWidget(down)
        box = self.box = QFrame()
        box.setObjectName("field")
        box.setMinimumHeight(34)
        box.setMaximumHeight(84)
        row = self.box_row = QHBoxLayout(box)
        row.setContentsMargins(10, 4, 8, 4)
        row.setSpacing(6)
        row.addWidget(self.edit, 1)
        row.addLayout(arrows)
        col = self.col = QVBoxLayout(self)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(6)
        col.addWidget(title_lbl)
        col.addWidget(box, 1)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._fit_label()

    def _fit_label(self):
        # Small label when the card is very short, or the field too narrow for the full-size word.
        # Measured on the longest of the three words, so all three labels change together.
        fm = QFontMetrics(ui_font(14))
        wide = max(fm.horizontalAdvance(t) for t in ("Hours", "Minutes", "Seconds")) > self.width()
        small = self._compact or wide
        if bool(self.title_lbl.property("compact")) != small:
            self.title_lbl.setProperty("compact", small)
            repolish(self.title_lbl)

    def set_compact(self, on: bool):
        """Smaller label, box and steppers, for a very short card."""
        self._compact = on
        self._fit_label()
        self.col.setSpacing(2 if on else 6)
        self.box.setMinimumHeight(22 if on else 34)
        self.box_row.setContentsMargins(*((8, 2, 6, 2) if on else (10, 4, 8, 4)))
        self.arrows.setSpacing(2 if on else 3)
        for b in self.steppers:
            b.setMinimumSize(*((14, 9) if on else (18, 12)))

    def set_value(self, v: int):
        self.value = max(0, min(self.maximum, v))
        text = self.edit.text()
        # While someone is typing, leave their text alone if it already means this value.
        if not (self.edit.hasFocus() and text.isdigit() and int(text) == self.value):
            self.edit.setText(f"{self.value:02d}")

    def commit(self):
        """Apply what was typed (clamped to the field's range) and show it as two digits."""
        text = self.edit.text()
        v = max(0, min(self.maximum, int(text))) if text.isdigit() else self.value
        changed = v != self.value
        self.value = v
        self.edit.setText(f"{v:02d}")
        if changed:
            self.changed.emit()

    def set_focus_ring(self, on: bool):
        self.box.setProperty("focus", on)
        repolish(self.box)

    def step(self, delta: int):
        text = self.edit.text()
        base = min(self.maximum, int(text)) if text.isdigit() else self.value
        v = base + delta
        if v > self.maximum:
            v = 0
        elif v < 0:
            v = self.maximum
        self.set_value(v)
        self.changed.emit()

    def wheelEvent(self, event):
        self.step(1 if event.angleDelta().y() > 0 else -1)


@register
class DurationSection(Section):
    id = "duration"
    title = "Set duration"
    description = "Hours, minutes and seconds for the countdown"
    default_size = (8, 6)
    min_size = (6, 4)

    def build(self):
        card = Card("Set duration")
        self.f_h = DigitField("Hours", 99)
        self.f_m = DigitField("Minutes", 59)
        self.f_s = DigitField("Seconds", 59)
        row = QHBoxLayout()
        row.setSpacing(12)
        for f in (self.f_h, self.f_m, self.f_s):
            f.changed.connect(self._edited)
            # Equal thirds: the digit font follows the width, so width must not follow the font.
            f.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
            row.addWidget(f, 1)
        hint = QLabel("Type a value, scroll or use the arrows. Presets can store this duration.")
        hint.setObjectName("hint")
        hint.setAlignment(Qt.AlignCenter)
        hint.setWordWrap(True)
        card.body.addLayout(row, 1)
        card.add_optional(hint, 230)
        card.compact_changed.connect(self._set_compact)
        self.on_duration(self.ctx.engine.duration)
        return card

    def _set_compact(self, on: bool):
        for f in (self.f_h, self.f_m, self.f_s):
            f.set_compact(on)

    def _edited(self):
        total = self.f_h.value * 3600 + self.f_m.value * 60 + self.f_s.value
        self.ctx.engine.set_duration(total)

    def on_duration(self, seconds: int):
        h, rem = divmod(seconds, 3600)
        m, s = divmod(rem, 60)
        self.f_h.set_value(h)
        self.f_m.set_value(m)
        self.f_s.set_value(s)
