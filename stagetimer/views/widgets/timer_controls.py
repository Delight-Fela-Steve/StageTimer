"""Timer controls shared by several sections.

Play / pause and reset buttons, the jog buttons, the live "time remaining"
readout with its status pill, the output mode buttons and the sound controls.
Sections build themselves from these, so a section never needs to import
another section.
"""

from PySide6.QtCore import QPointF, QRectF, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPen
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QGraphicsDropShadowEffect,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLayout,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from ...engine import LEVEL_NORMAL, MINUS, short_time
from ..theme import (
    ACCENT,
    COLOR_DANGER,
    COLOR_NORMAL,
    COLOR_WARN,
    INK,
    OK_GREEN,
    TEXT,
    TEXT_MUTED,
    caps_font,
    repolish,
    timer_color,
    ui_font,
)
from .icons import IconButton
from .labels import FitLabel


# ----- play / pause and reset --------------------------------------------

def play_button(ctx, diameter: float = 0.7) -> IconButton:
    """Orange round start / pause button with a soft glow."""
    b = IconButton("play", INK, scale=0.36, fill=ACCENT, glow=True, diameter=diameter)
    b.setToolTip("Start / pause (Space)")
    b.clicked.connect(ctx.engine.toggle)
    b.set_kind("pause" if ctx.engine.running else "play")
    return b


def reset_button(ctx, diameter: float = 0.56) -> IconButton:
    """Glass round reset button."""
    b = IconButton("reset", TEXT, scale=0.42, fill="#40ffffff", border="#3cffffff", diameter=diameter)
    b.setToolTip("Reset to set duration (R)")
    b.clicked.connect(ctx.engine.reset)
    return b


# ----- jog ---------------------------------------------------------------

STEPS = (-5, -1, 1, 5)  # minutes, in display order
JOG_FONT_PX = 17  # matches QPushButton#jog in the theme


class JogGrid(QWidget):
    """One row of four buttons, or two rows of two when the space is tall and narrow."""

    def __init__(self, buttons, wide_only: bool = False):
        super().__init__()
        self.buttons = buttons
        self.wide_only = wide_only
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(14)
        self.columns = 0
        self._place(4)

    def _place(self, columns: int):
        if columns == self.columns:
            return
        self.columns = columns
        for b in self.buttons:
            self.grid.removeWidget(b)
        for i, b in enumerate(self.buttons):
            self.grid.addWidget(b, i // columns, i % columns)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        w, h = self.width(), self.height()
        self._place(2 if not self.wide_only and w < 380 and h > 110 else 4)
        # Drop the " min" suffix when the buttons are too narrow for it.
        per = (w - (self.columns - 1) * 14) / self.columns
        fm = QFontMetrics(ui_font(JOG_FONT_PX))
        short_need = max(fm.horizontalAdvance(b.property("short")) for b in self.buttons) + 34
        # Narrower still: smaller text, less padding and tighter gaps.
        narrow = per < short_need
        self.grid.setSpacing(6 if narrow else 14)
        per = (w - (self.columns - 1) * self.grid.spacing()) / self.columns
        for b in self.buttons:
            if bool(b.property("narrow")) != narrow:
                b.setProperty("narrow", narrow)
                repolish(b)
            full, short = b.property("full"), b.property("short")
            need = fm.horizontalAdvance(full) + 34
            b.setText(full if not narrow and per >= need else short)


def jog_button(ctx, mins: int) -> QPushButton:
    """Button that moves the countdown by ``mins`` minutes (negative removes time)."""
    short = ("+" if mins > 0 else MINUS) + str(abs(mins))
    b = QPushButton(short + " min")
    b.setProperty("full", short + " min")
    b.setProperty("short", short)
    b.setObjectName("jog")
    b.setFocusPolicy(Qt.NoFocus)
    b.setMinimumHeight(32)
    b.setMinimumWidth(10)
    b.setMaximumHeight(72)
    b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
    n = abs(mins)
    b.setToolTip(f"{'Add' if mins > 0 else 'Remove'} {n} minute{'s' if n > 1 else ''}")
    b.clicked.connect(lambda _=False, s=mins * 60: ctx.engine.jog(s))
    return b


# ----- time remaining ----------------------------------------------------

class StatusPill(QWidget):
    """Rounded pill with a coloured dot and a short status text."""

    def __init__(self):
        super().__init__()
        self.text = ""
        self.dot = QColor(ACCENT)
        self.setFont(ui_font(17))

    def set_status(self, text: str, dot: str):
        if text == self.text and QColor(dot) == self.dot:
            return
        self.text = text
        self.dot = QColor(dot)
        self.updateGeometry()
        self.update()

    def sizeHint(self):
        fm = QFontMetrics(self.font())
        return QSize(fm.horizontalAdvance(self.text) + 76, fm.height() + 24)

    def minimumSizeHint(self):
        return self.sizeHint()

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        p.setPen(QPen(QColor(255, 255, 255, 22), 1))
        p.setBrush(QColor(255, 255, 255, 20))
        p.drawRoundedRect(r, r.height() / 2, r.height() / 2)
        p.setPen(Qt.NoPen)
        p.setBrush(self.dot)
        p.drawEllipse(QPointF(r.left() + 30, r.center().y()), 6, 6)
        p.setPen(QColor(TEXT))
        p.setFont(self.font())
        p.drawText(r.adjusted(50, 0, -20, 0), Qt.AlignVCenter | Qt.AlignLeft, self.text)


class RemainingView(QWidget):
    """"TIME REMAINING" caption, the live digits (glowing when amber or red) and the status pill.

    With ``pill_row`` False the pill is left out of the layout, so the owner can place it.
    """

    def __init__(self, ctx, caption_px: int = 14, pill_row: bool = True):
        super().__init__()
        self.ctx = ctx
        caption = self.caption = QLabel("Time remaining")
        caption.setObjectName("cardTitle")
        caption.setFont(caps_font(caption_px, QFont.Medium, 2.6))
        caption.setAlignment(Qt.AlignCenter)
        self.label = FitLabel("00:00", COLOR_NORMAL, fill=0.86, min_height=24)
        self.glow = QGraphicsDropShadowEffect()
        self.glow.setOffset(0, 0)
        self.glow.setBlurRadius(70)
        self.glow.setEnabled(False)
        self.label.setGraphicsEffect(self.glow)
        self.pill = StatusPill()
        col = QVBoxLayout(self)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(8)
        col.addWidget(caption)
        col.addWidget(self.label, 1)
        self.pill_row = pill_row
        if pill_row:
            col.addLayout(self.centred(self.pill))
        self._color = None

    def resizeEvent(self, event):
        super().resizeEvent(event)
        # Small boxes: digits first, then the caption, then the status pill.
        self.caption.setVisible(self.height() >= 110 and self.width() >= 200)
        if self.pill_row:
            self.pill.setVisible(self.height() >= 170 and self.width() >= 240)

    @staticmethod
    def centred(widget):
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(widget)
        row.addStretch(1)
        return row

    def on_state(self, state):
        level = state["level"]
        color = timer_color(level)
        self.label.set_text(state["timer_text"], color)
        if color != self._color:
            self._color = color
            glow = QColor(color)
            glow.setAlpha(190)
            self.glow.setColor(glow)
            self.glow.setEnabled(level != LEVEL_NORMAL)
        self.pill.set_status(*self._status(state))

    def _status(self, state):
        config = self.ctx.engine.config
        remaining = state["remaining"]
        running = state["running"]
        if state["overtime"] or remaining < 0:
            return "Overtime \u00b7 time is up", COLOR_DANGER
        if remaining <= 0:
            return "Time is up", COLOR_DANGER
        if not running and abs(remaining - self.ctx.engine.duration) < 0.05:
            return "Ready", ACCENT
        if remaining <= config.danger_seconds:
            return f"Under {short_time(config.danger_seconds)} \u00b7 final seconds", COLOR_DANGER
        if remaining <= config.warn_seconds:
            return f"Under {short_time(config.warn_seconds)} \u00b7 warning", COLOR_WARN
        if running:
            return "Running", OK_GREEN
        return "Paused", TEXT_MUTED


# ----- output mode -------------------------------------------------------

DENSE_HEIGHT = 22  # shortest button in the stacked column
MIN_FONT_PX = 10

TIPS = {
    "timer": "Show the countdown",
    "clock": "Show the time of day",
    "black": "Blank the screen",
    "test": "Alignment pattern with screen name and resolution",
}


class SideScroll(QScrollArea):
    """Scroll area whose ordinary (vertical) mouse wheel scrolls sideways."""

    def wheelEvent(self, event):
        bar = self.horizontalScrollBar()
        delta = event.angleDelta()
        step = delta.x() if abs(delta.x()) > abs(delta.y()) else delta.y()
        if bar.maximum() > 0 and step:
            bar.setValue(bar.value() - step // 2)
            event.accept()
        else:
            event.ignore()


class ModeButtons(QWidget):
    """Timer / Clock / Black / Test, stacked (or one scrollable row when short);
    the current one is a white pill."""

    def __init__(self, ctx, spacing: int = 12):
        super().__init__()
        self.spacing = spacing
        self.scroll = SideScroll()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll.viewport().setAutoFillBackground(False)
        inner = self.inner = QWidget()
        inner.setObjectName("modeRow")  # transparent in the theme, like the schedule list
        # Ignored: the scroll area sizes the buttons to the visible area, except for the
        # explicit minimum width the row sets so its buttons keep whole words.
        inner.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        grid = self.grid = QGridLayout(inner)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(spacing)
        grid.setSizeConstraint(QLayout.SetNoConstraint)
        self.scroll.setWidget(inner)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(self.scroll)
        self.setMinimumHeight(40)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.columns = 0
        self.group = QButtonGroup(self)
        self.group.setExclusive(True)
        self.buttons = {}
        for mode, tip in TIPS.items():
            b = QPushButton(mode.capitalize())
            b.setObjectName("mode")
            b.setCheckable(True)
            b.setFocusPolicy(Qt.NoFocus)
            b.setToolTip(tip)
            b.setMinimumHeight(28)
            b.setMaximumHeight(60)
            b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            b.setChecked(mode == ctx.engine.mode)
            b.clicked.connect(lambda _=False, m=mode: ctx.engine.set_mode(m))
            self.group.addButton(b)
            self.buttons[mode] = b
        self._place(1)

    def _place(self, columns: int):
        if columns == self.columns:
            return
        self.columns = columns
        buttons = list(self.buttons.values())
        for b in buttons:
            self.grid.removeWidget(b)
        for i, b in enumerate(buttons):
            self.grid.addWidget(b, i // columns, i % columns)
        for r in range(4):
            self.grid.setRowStretch(r, 1 if r < 4 // columns else 0)
        row = columns > 1
        for b in buttons:
            # In a row there is no room for the left inset: centre smaller text.
            b.setProperty("row", row)
            repolish(b)
            b.setMinimumWidth(b.sizeHint().width() if row else 0)
            b.setMaximumHeight(40 if row else 60)
        if row:
            self.inner.setMinimumWidth(
                sum(b.minimumWidth() for b in buttons) + self.grid.spacing() * (len(buttons) - 1))
            self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        else:
            self.inner.setMinimumWidth(0)
            self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        h = self.height()
        if h >= 4 * 40 + 3 * self.spacing:
            self.grid.setSpacing(self.spacing)
            self._place(1)
            self._set_dense(False)
        elif h >= 4 * 32 + 3 * 4:
            self.grid.setSpacing(4)
            self._place(1)
            self._set_dense(False)
        elif h >= 4 * DENSE_HEIGHT + 3 * 4:
            # Still a column, with shorter buttons and slightly smaller text.
            self.grid.setSpacing(4)
            self._place(1)
            self._set_dense(True)
        else:
            # Too short for a column of four: one row that scrolls sideways.
            self.grid.setSpacing(6)
            self._set_dense(False)
            self._place(4)
            self._show_checked()
        self._fit_width()

    def _fit_width(self):
        """In a narrow column: centre the text and shrink it until the longest word fits."""
        narrow, px = False, None
        if self.columns == 1:
            base = 15 if self.buttons["timer"].property("dense") else 17
            widest = max(QFontMetrics(ui_font(base)).horizontalAdvance(b.text()) for b in self.buttons.values())
            room = self.width() - 2  # the border
            if widest + 20 + 14 > room:  # the theme's left inset and right padding
                narrow = True
                fit = int(base * (room - 12) / widest)  # 6 px padding a side when centred
                px = max(MIN_FONT_PX, min(base, fit))
        sheet = f"font-size: {px}px;" if px is not None else ""
        for b in self.buttons.values():
            if bool(b.property("narrow")) != narrow:
                b.setProperty("narrow", narrow)
                repolish(b)
            if b.styleSheet() != sheet:
                b.setStyleSheet(sheet)

    def _set_dense(self, on: bool):
        for b in self.buttons.values():
            if bool(b.property("dense")) != on:
                b.setProperty("dense", on)
                repolish(b)
                b.setMinimumHeight(DENSE_HEIGHT if on else 28)

    def _show_checked(self):
        # Deferred: right after a relayout the buttons are not in their new places yet.
        QTimer.singleShot(0, self._scroll_to_checked)

    def _scroll_to_checked(self):
        b = self.group.checkedButton()
        if b is not None and self.columns > 1:
            self.scroll.ensureWidgetVisible(b, 8, 0)

    def on_state(self, state):
        b = self.buttons.get(state["mode"])
        if b is not None and not b.isChecked():
            b.setChecked(True)
            self._show_checked()


# ----- sounds ------------------------------------------------------------

class SoundControls(QWidget):
    """Off / On toggle, Test and Stop in one row, or the toggle above the other two when narrow."""

    SPACING = 8

    def __init__(self, ctx):
        super().__init__()
        self.ctx = ctx
        sounds = ctx.sounds
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(self.SPACING)
        self.two_rows = None
        self.toggle = QPushButton()
        self.toggle.setCheckable(True)
        self.toggle.setToolTip("Play alerts at the amber point, red point and zero")
        self.toggle.setChecked(sounds.enabled)
        self.toggle.toggled.connect(self._toggled)
        test = QPushButton("Test")
        test.setToolTip("Play the zero alert once")
        stop = QPushButton("Stop")
        stop.setToolTip("Stop any sound that is playing")
        self.buttons = (self.toggle, test, stop)
        for b in self.buttons:
            b.setObjectName("compact")
            b.setFocusPolicy(Qt.NoFocus)
            b.setMinimumHeight(34)
            b.setMaximumHeight(56)
            b.setMinimumWidth(10)
            b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        test.clicked.connect(sounds.test)
        stop.clicked.connect(sounds.kill)
        self._label()
        self._place(False)

    def _place(self, two_rows: bool):
        if two_rows == self.two_rows:
            return
        self.two_rows = two_rows
        for b in self.buttons:
            self.grid.removeWidget(b)
        toggle, test, stop = self.buttons
        if two_rows:
            self.grid.addWidget(toggle, 0, 0, 1, 2)
            self.grid.addWidget(test, 1, 0)
            self.grid.addWidget(stop, 1, 1)
            self.grid.setColumnStretch(2, 0)
        else:
            for i, b in enumerate(self.buttons):
                self.grid.addWidget(b, 0, i)
            self.grid.setColumnStretch(2, 1)
        self.grid.setColumnStretch(0, 1)
        self.grid.setColumnStretch(1, 1)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        # Each button needs its widest word plus the #compact padding (2 px a side) and border.
        need = max(b.fontMetrics().horizontalAdvance(t) for b, t in zip(self.buttons, ("Off", "Test", "Stop"))) + 8
        per = (self.width() - 2 * self.SPACING) / 3
        self._place(per < need)

    def _toggled(self, on: bool):
        self.ctx.sounds.enabled = on
        self.ctx.settings["sounds_enabled"] = on
        self._label()

    def _label(self):
        self.toggle.setText("On" if self.ctx.sounds.enabled else "Off")
