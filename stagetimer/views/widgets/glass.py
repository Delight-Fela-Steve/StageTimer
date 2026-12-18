"""Building blocks for the glass look: backdrop, cards, dialogs and a time field."""

from PySide6.QtCore import QEvent, QPointF, QRectF, Qt, QTime, Signal
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPainterPath, QPen, QRadialGradient
from PySide6.QtWidgets import (
    QAbstractSpinBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QSizeGrip,
    QSizePolicy,
    QTimeEdit,
    QVBoxLayout,
    QWidget,
)

from ..theme import BASE, TEXT, caps_font, repolish, ui_font
from .icons import IconButton

ZERO = QTime(0, 0)
TIME_MAX_SECONDS = 23 * 3600 + 59 * 60 + 59


def _glow(p: QPainter, rect: QRectF, cx: float, cy: float, radius: float, color: str, alpha: int):
    grad = QRadialGradient(QPointF(cx, cy), max(1.0, radius))
    inner = QColor(color)
    inner.setAlpha(alpha)
    outer = QColor(color)
    outer.setAlpha(0)
    grad.setColorAt(0.0, inner)
    grad.setColorAt(1.0, outer)
    p.fillRect(rect, grad)


def paint_backdrop(p: QPainter, rect: QRectF, variant: str = "window"):
    """Warm dark background: base colour with an orange glow above and a red one below."""
    rect = QRectF(rect)
    w, h = rect.width(), rect.height()
    big = max(w, h)
    x, y = rect.x(), rect.y()
    p.fillRect(rect, QColor(BASE))
    if variant == "output":
        _glow(p, rect, x + w * 0.5, y - h * 0.05, big * 0.55, "#7a2e0c", 170)
        _glow(p, rect, x - w * 0.02, y + h * 1.02, big * 0.38, "#5e1712", 150)
    elif variant == "dialog":
        _glow(p, rect, x + w * 0.35, y - h * 0.08, big * 0.7, "#6e2a0e", 150)
        _glow(p, rect, x + w * 1.0, y + h * 1.05, big * 0.55, "#5a1611", 120)
    else:
        _glow(p, rect, x + w * 0.42, y - h * 0.08, big * 0.62, "#8a3a12", 205)
        _glow(p, rect, x + w * 1.02, y + h * 1.05, big * 0.5, "#7a1c14", 175)
        _glow(p, rect, x - w * 0.05, y + h * 0.55, big * 0.35, "#000000", 90)


class GlassBackground(QWidget):
    """Plain container that paints the backdrop behind its children."""

    def __init__(self, parent=None, variant: str = "window"):
        super().__init__(parent)
        self.variant = variant
        self.setAttribute(Qt.WA_OpaquePaintEvent)

    def paintEvent(self, _event):
        p = QPainter(self)
        paint_backdrop(p, QRectF(self.rect()), self.variant)


class Card(QFrame):
    """Rounded translucent panel with an optional uppercase title and corner widget.

    Add content to ``card.body`` (a QVBoxLayout).
    """

    COMPACT_HEIGHT = 110  # below this the card goes compact: least padding, smaller title

    compact_changed = Signal(bool)

    def __init__(self, title: str = "", corner: QWidget = None, margins=(26, 24, 26, 24), spacing: int = 16):
        super().__init__()
        self.setObjectName("card")
        self.body = QVBoxLayout(self)
        self.body.setContentsMargins(*margins)
        self.body.setSpacing(spacing)
        self._roomy = (tuple(margins), spacing)
        self._tight = (tuple(min(m, 16) for m in margins), min(spacing, 8))
        left, _top, right, _bottom = margins
        self._compact = ((min(left, 12), 10, min(right, 12), 10), min(spacing, 4))
        self.compact = False
        self._optional = []  # (widget, smallest card height that still shows it)
        self.title_label = None
        self.corner = corner
        if title or corner is not None:
            row = QHBoxLayout()
            row.setContentsMargins(0, 0, 0, 0)
            row.setSpacing(8)
            if title:
                self.title_label = QLabel(title)
                self.title_label.setObjectName("cardTitle")
                self.title_label.setFont(caps_font(13))
                row.addWidget(self.title_label)
            row.addStretch(1)
            if corner is not None:
                row.addWidget(corner)
            self.body.addLayout(row)

    def add_optional(self, widget: QWidget, min_height: int, stretch: int = 0):
        """Add a widget that is hidden whenever the card is shorter than ``min_height``."""
        self.body.addWidget(widget, stretch)
        self._optional.append((widget, min_height))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        # Small cards: tighter padding, so the content keeps its room.
        compact = self.height() < self.COMPACT_HEIGHT
        if compact:
            margins, spacing = self._compact
        elif self.height() < 170 or self.width() < 200:
            margins, spacing = self._tight
        else:
            margins, spacing = self._roomy
        if self.body.spacing() != spacing or self.body.contentsMargins().top() != margins[1]:
            self.body.setContentsMargins(*margins)
            self.body.setSpacing(spacing)
        if self.title_label is not None:
            self._fit_title(compact, margins)
        if compact != self.compact:
            self.compact = compact
            self.compact_changed.emit(compact)

    # Title fonts from largest to smallest: (pixel size, letter spacing).
    TITLE_SIZES = ((13, 2.2), (11, 1.6), (10, 1.2))

    def _fit_title(self, compact: bool, margins):
        """Largest title font that fits beside the corner widget (small ones only when compact)."""
        avail = self.width() - margins[0] - margins[2] - 2
        if self.corner is not None and self.corner.isVisible():
            avail -= self.corner.sizeHint().width() + 8
        sizes = self.TITLE_SIZES[1:] if compact else self.TITLE_SIZES
        text = self.title_label.text()
        for px, spacing in sizes:
            font = caps_font(px, spacing=spacing)
            if QFontMetrics(font).horizontalAdvance(text) <= avail:
                break
        current = self.title_label.font()
        if current.pixelSize() != px or current.letterSpacing() != spacing:
            self.title_label.setFont(font)
        for widget, min_height in self._optional:
            widget.setVisible(self.height() >= min_height)


class GlassDialog(QDialog):
    """Frameless rounded dialog with a title, a close button and a draggable header."""

    RADIUS = 34
    HEADER = 96  # px from the top that drags the window

    def __init__(self, title: str, parent=None, resizable: bool = False, margins=(40, 32, 40, 32)):
        super().__init__(parent, Qt.Dialog | Qt.FramelessWindowHint)
        self.setObjectName("glassDialog")
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowTitle(title)
        self._drag = None

        title_lbl = QLabel(title)
        title_lbl.setObjectName("dialogTitle")
        title_lbl.setFont(ui_font(30, QFont.Bold))
        close = IconButton("close", TEXT, scale=0.34)
        close.setObjectName("closeBtn")
        close.setFixedSize(52, 52)
        close.setToolTip("Close (Esc)")
        close.clicked.connect(self.reject)
        header = QHBoxLayout()
        header.addWidget(title_lbl)
        header.addStretch(1)
        header.addWidget(close)

        root = QVBoxLayout(self)
        root.setContentsMargins(*margins)
        root.setSpacing(24)
        root.addLayout(header)
        self.body = QVBoxLayout()
        self.body.setSpacing(22)
        root.addLayout(self.body, 1)

        self.grip = None
        if resizable:
            self.grip = QSizeGrip(self)
            self.grip.setFixedSize(20, 20)
            self.grip.setStyleSheet("background: transparent;")

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.grip is not None:
            self.grip.move(self.width() - 30, self.height() - 30)

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        path = QPainterPath()
        path.addRoundedRect(rect, self.RADIUS, self.RADIUS)
        p.save()
        p.setClipPath(path)
        paint_backdrop(p, rect, "dialog")
        p.restore()
        p.setPen(QPen(QColor(255, 255, 255, 34), 1))
        p.setBrush(Qt.NoBrush)
        p.drawPath(path)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and event.position().y() <= self.HEADER:
            self._drag = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._drag is not None and event.buttons() & Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag)
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._drag = None
        super().mouseReleaseEvent(event)


def to_qtime(seconds: int) -> QTime:
    return ZERO.addSecs(max(0, min(int(seconds), TIME_MAX_SECONDS)))


class TimeField(QWidget):
    """HH:MM:SS field with painted up/down steppers.

    Click hours, minutes or seconds and use the arrows (or the mouse wheel).
    The steppers take no focus, so the part the operator clicked stays selected.
    """

    changed = Signal()

    def __init__(self, seconds: int = 0, stepper_size=(20, 14)):
        super().__init__()
        self.time = QTimeEdit(to_qtime(seconds))
        self.time.setObjectName("timeField")
        self.time.setDisplayFormat("HH:mm:ss")
        self.time.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.time.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        self.time.setButtonSymbols(QAbstractSpinBox.NoButtons)
        self.time.setToolTip("Click hours, minutes or seconds, then use the arrows")
        self.time.timeChanged.connect(lambda _t: self.changed.emit())
        self.time.installEventFilter(self)

        self.steppers = QWidget()
        arrows = QVBoxLayout(self.steppers)
        arrows.setContentsMargins(0, 0, 0, 0)
        arrows.setSpacing(2)
        for kind, step, tip in (("up", 1, "Increase"), ("down", -1, "Decrease")):
            b = IconButton(kind, TEXT, scale=0.5)
            b.setObjectName("stepper")
            b.setFixedSize(*stepper_size)
            b.setToolTip(f"{tip} the selected part of the time")
            b.setAutoRepeat(True)
            b.setAutoRepeatDelay(350)
            b.setAutoRepeatInterval(80)
            b.clicked.connect(lambda _=False, s=step: self.time.stepBy(s))
            arrows.addWidget(b)

        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(4)
        row.addWidget(self.time)
        row.addWidget(self.steppers)

    def _deselect(self):
        inner = self.time.findChild(QLineEdit)
        if inner is not None:
            inner.deselect()

    def eventFilter(self, obj, event):
        # Moving on to another field: drop this one's highlight so only one shows.
        if obj is self.time and event.type() == QEvent.FocusOut:
            self._deselect()
        return False

    def seconds(self) -> int:
        return ZERO.secsTo(self.time.time())

    def set_seconds(self, seconds: int):
        self.time.setTime(to_qtime(seconds))

    def set_editing(self, on: bool):
        """Editable with steppers, or a plain read-only readout that ignores the mouse."""
        self.steppers.setVisible(on)
        self.time.setReadOnly(not on)
        self.time.setAttribute(Qt.WA_TransparentForMouseEvents, not on)
        self.time.setFocusPolicy(Qt.ClickFocus if on else Qt.NoFocus)
        if not on:
            self.time.clearFocus()
            # The inner text box keeps (and paints) the last selected part even without
            # focus, so drop the selection when the field goes back to a plain readout.
            self._deselect()
        self.time.setProperty("editing", on)
        repolish(self.time)
