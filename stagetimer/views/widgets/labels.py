"""Text that sizes itself to fit: a font helper and two auto-fitting labels."""

from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter
from PySide6.QtWidgets import QLabel, QSizePolicy, QWidget

from ..theme import font_family, ui_font

TNUM = QFont.Tag("tnum")


def fitted_font(text: str, rect: QRect, fill: float = 0.9, bold: bool = False, weight=None) -> QFont:
    """Largest font at which ``text`` fits inside ``rect`` (scaled by ``fill``)."""
    font = QFont(font_family())
    if weight is not None:
        font.setWeight(weight)
    else:
        font.setBold(bold)
    font.setFeature(TNUM, 1)  # equal-width digits, so the time does not shift as it counts
    font.setPixelSize(200)
    fm = QFontMetrics(font)
    lines = text.split("\n") or [""]
    w = max(fm.horizontalAdvance(line) for line in lines) or 1
    h = fm.height() * len(lines) or 1
    scale = min(rect.width() * fill / w, rect.height() * fill / h)
    font.setPixelSize(max(8, int(200 * scale)))
    return font


class FitLabel(QWidget):
    """Text that scales to fill its box, sized by a digit template so it does not jitter."""

    def __init__(self, text: str = "", color: str = "#f7efe9", fill: float = 0.82, parent=None,
                 weight=QFont.Medium, align=Qt.AlignCenter, min_height: int = 60):
        super().__init__(parent)
        self.text = text
        self.color = QColor(color)
        self.fill = fill
        self.weight = weight
        self.align = align
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMinimumHeight(min_height)

    def set_text(self, text: str, color: str = None):
        changed = text != self.text
        self.text = text
        if color is not None and QColor(color) != self.color:
            self.color = QColor(color)
            changed = True
        if changed:
            self.update()

    def paintEvent(self, _event):
        if not self.text:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.TextAntialiasing)
        template = "".join("0" if ch.isdigit() else ch for ch in self.text)
        p.setFont(fitted_font(template, self.rect(), self.fill, weight=self.weight))
        p.setPen(self.color)
        p.drawText(self.rect(), self.align, self.text)


class FitWidthLabel(QLabel):
    """Label whose font shrinks (down to a floor) so the text always fits its width.

    With ``by_word`` (for word-wrapped labels) only the widest word has to fit.
    The size goes in the label's own style sheet, so it also beats a theme font-size.
    """

    def __init__(self, text: str, px: int, weight=QFont.Normal, minimum: int = 11, by_word: bool = False):
        super().__init__(text)
        self.px = px
        self.weight = weight
        self.minimum = minimum
        self.by_word = by_word
        self._fitted = None
        self.setFont(ui_font(px, weight))
        self.setMinimumWidth(10)

    def setText(self, text: str):
        super().setText(text)
        self.fit()

    def sizeHint(self):
        # Ask for the full-size width, so the label grows back once there is room again.
        hint = super().sizeHint()
        if not self.by_word:
            full = QFontMetrics(ui_font(self.px, self.weight)).horizontalAdvance(self.text()) + 2
            hint.setWidth(max(hint.width(), full))
        return hint

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.fit()

    def fit(self):
        fm = QFontMetrics(ui_font(self.px, self.weight))
        parts = self.text().split() if self.by_word else [self.text()]
        width = max((fm.horizontalAdvance(p) for p in parts), default=0) or 1
        px = max(self.minimum, min(self.px, int(self.px * (self.width() - 1) / width)))
        if px != self._fitted:
            self._fitted = px
            self.setStyleSheet(f"font-size: {px}px;")
