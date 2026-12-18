"""Fullscreen output window for the external monitor (projector, confidence monitor, TV).

It only draws: ``update_state(state)`` receives the engine's state dict and
repaints. The web view (``views/web/index.html``) follows the same layout rules.
"""

from PySide6.QtCore import QRect, QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QFont,
    QFontMetrics,
    QGuiApplication,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
)
from PySide6.QtWidgets import QWidget

from .. import theme
from ..widgets.glass import paint_backdrop
from ..widgets.labels import fitted_font

# Message sizing. The output screen can be at the back of the room, so a message is
# shown big: at least MSG_MIN of the screen height, never more than MSG_MAX. Its area
# starts at SHARE_MIN of the screen (timer about 60%, message about 40%) and grows,
# up to SHARE_MAX, while the text would otherwise drop below MSG_MIN. The timer
# shrinks into whatever is left above the message.
MSG_MIN = 0.08
MSG_MAX = 0.12
SHARE_MIN = 0.40
SHARE_MAX = 0.70
SHARE_STEP = 0.025
LINE_HEIGHT = 1.12  # message line spacing, as a multiple of the font size


def screen_label(screen) -> str:
    """Human-friendly screen name, e.g. 'Screen 2 (DELL U2419H)'."""
    screens = QGuiApplication.screens()
    index = screens.index(screen) + 1 if screen in screens else 0
    model = (screen.model() or "").strip()
    return f"Screen {index} ({model})" if model else f"Screen {index}"


class OutputWindow(QWidget):
    def __init__(self, settings):
        super().__init__(None, Qt.Window | Qt.FramelessWindowHint)
        self.settings = settings
        self.setWindowTitle("Countdown Output")
        self.setCursor(Qt.BlankCursor)
        self.setAttribute(Qt.WA_OpaquePaintEvent)
        self.state = {}
        self._msg_layout = None  # (key, result) of the last message layout
        self.screen_obj = None

        app = QGuiApplication.instance()
        app.screenAdded.connect(lambda _s: self.place())
        app.screenRemoved.connect(lambda _s: self.place())

    # ----- placement -----------------------------------------------------

    def target_screen(self):
        screens = QGuiApplication.screens()
        wanted = self.settings["output_screen"]
        if wanted:
            for s in screens:
                if s.name() == wanted:
                    return s
        primary = QGuiApplication.primaryScreen()
        for s in screens:
            if s is not primary:
                return s
        return primary

    def has_external(self) -> bool:
        return self.target_screen() is not QGuiApplication.primaryScreen()

    def place(self):
        """Move to the target screen: fullscreen on an external one, windowed otherwise."""
        if not self.settings["output_visible"]:
            self.hide()
            return
        screen = self.target_screen()
        self.screen_obj = screen
        geo = screen.geometry()
        if self.has_external():
            self.setWindowFlag(Qt.FramelessWindowHint, True)
            self.showNormal()
            self.setScreen(screen)
            self.setGeometry(geo)
            self.showFullScreen()
        else:
            # Single monitor: a normal resizable window so the control panel stays usable.
            self.setWindowFlag(Qt.FramelessWindowHint, False)
            self.setCursor(Qt.ArrowCursor)
            self.showNormal()
            self.resize(int(geo.width() * 0.45), int(geo.height() * 0.45))
            self.move(geo.x() + geo.width() - self.width() - 40, geo.y() + 60)
            self.show()
            return
        self.setCursor(Qt.BlankCursor)

    # ----- rendering -----------------------------------------------------

    def update_state(self, state: dict):
        self.state = state
        self.update()

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.TextAntialiasing)
        s = self.state
        mode = s.get("mode", "timer")
        if mode in ("black", "test"):
            p.fillRect(self.rect(), Qt.black)
            if mode == "test":
                self._paint_test(p)
            return

        full = self.rect()
        height = full.height()
        paint_backdrop(p, QRectF(full), "output")
        # Keep content clear of the edges (projector overscan, bezels).
        pad_x = int(full.width() * 0.04)
        pad_y = int(height * 0.04)
        content = full.adjusted(pad_x, pad_y, -pad_x, -pad_y)

        if mode == "clock":
            text, color, visible = s.get("clock_text", ""), "#ffffff", True
            caption = "Current time"
            top_reserve = 0
        else:
            text = s.get("timer_text", "")
            color = theme.timer_color(s.get("level"))
            visible = s.get("timer_visible", True)
            caption = "Time remaining"
            # Small time of day in the top-right corner.
            corner_font = theme.ui_font(max(10, int(height * 0.035)))
            p.setFont(corner_font)
            p.setPen(QColor(theme.TEXT_MUTED))
            p.drawText(content, Qt.AlignTop | Qt.AlignRight, s.get("clock_text", "")[:5])
            top_reserve = QFontMetrics(corner_font).height()

        # Message in a rounded bar along the bottom, sized to its text.
        bar = None
        message = s.get("message", "")
        avail = content.height() - top_reserve
        if message:
            inset = int(content.width() * 0.04)
            lines, msg_font, bar_h, pad_v = self._layout_message(
                message, content.width() - 2 * inset, avail, height)
            bar = QRect(content.x(), content.bottom() - bar_h + 1, content.width(), bar_h)
            self._paint_bar(p, bar, height)
            p.setFont(msg_font)
            p.setPen(QColor("#ffffff"))
            line_h = int(msg_font.pixelSize() * LINE_HEIGHT)
            for i, line in enumerate(lines):  # drawn per line for the tighter spacing
                p.drawText(QRect(bar.x() + inset, bar.y() + pad_v + i * line_h,
                                 bar.width() - 2 * inset, line_h), Qt.AlignCenter, line)

        if not text:
            return
        cap_font = theme.caps_font(max(9, int(height * 0.022)), spacing=max(1.0, height * 0.003))
        cap_h = QFontMetrics(cap_font).height()
        gap = int(height * 0.06)
        # Without a message the digits are about 62% of the screen width, sized by a
        # fixed-width template so they do not jitter.
        template = "".join("0" if ch.isdigit() else ch for ch in text)
        box = QRect(0, 0, int(full.width() * 0.62), int(content.height() * 0.45))
        timer_font = fitted_font(template, box, 1.0, weight=QFont.Medium)
        fm = QFontMetrics(timer_font)
        if bar is None:
            # Centre caption plus the visible digit height on the screen; the font's
            # ascent leaves empty space above the digits that should not count.
            block = cap_h + gap + fm.capHeight()
            top = content.y() + (content.height() - block) // 2
            top = max(top, content.y() + top_reserve)
        else:
            # The timer takes the space above the message and shrinks to fit it.
            zone_top = content.y() + top_reserve
            zone_h = bar.top() - int(height * 0.04) - zone_top
            gap = min(gap, int(zone_h * 0.08))
            if zone_h - cap_h - gap < zone_h * 0.6:
                cap_h = gap = 0  # a tight zone: drop the caption, keep the digits big
            room = max(8, zone_h - cap_h - gap)
            if fm.capHeight() > room:
                timer_font.setPixelSize(max(8, int(timer_font.pixelSize() * room / fm.capHeight())))
                fm = QFontMetrics(timer_font)
            block = cap_h + gap + fm.capHeight()
            top = zone_top + (zone_h - block) // 2
        lead = fm.ascent() - fm.capHeight()

        if cap_h:
            p.setFont(cap_font)
            p.setPen(QColor(theme.TEXT_MUTED))
            p.drawText(QRect(content.x(), top, content.width(), cap_h), Qt.AlignCenter, caption)
        if visible:
            p.setFont(timer_font)
            p.setPen(QColor(color))
            digits = QRect(content.x(), top + cap_h + gap - lead, content.width(), fm.height())
            p.drawText(digits, Qt.AlignHCenter | Qt.AlignTop, text)

    @staticmethod
    def _paint_bar(p: QPainter, bar: QRect, height: int):
        r = QRectF(bar)
        radius = min(r.height() / 2, height * 0.045)
        path = QPainterPath()
        path.addRoundedRect(r, radius, radius)
        grad = QLinearGradient(r.topLeft(), r.topRight())
        grad.setColorAt(0.0, QColor(122, 30, 26, 170))
        grad.setColorAt(0.4, QColor(66, 30, 26, 150))
        grad.setColorAt(1.0, QColor(52, 32, 28, 150))
        p.setPen(QPen(QColor(255, 255, 255, 40), max(1, height // 900)))
        p.setBrush(grad)
        p.drawPath(path)

    @staticmethod
    def _wrap(message: str, fm: QFontMetrics, width: int) -> list:
        """Word-wrap ``message`` to ``width`` pixels, keeping the operator's own line breaks."""
        lines = []
        for para in message.split("\n"):
            line = ""
            for word in para.split():
                trial = f"{line} {word}" if line else word
                if line and fm.horizontalAdvance(trial) > width:
                    lines.append(line)
                    line = word
                else:
                    line = trial
            lines.append(line)
        return lines

    def _fit_message(self, message: str, width: int, text_h: int, largest: int):
        """Largest font (up to ``largest`` px) at which the wrapped message fits."""
        def attempt(px):
            font = QFont(theme.font_family())
            font.setPixelSize(px)
            fm = QFontMetrics(font)
            lines = self._wrap(message, fm, width)
            ok = (len(lines) * int(px * LINE_HEIGHT) <= text_h
                  and max(fm.horizontalAdvance(l) for l in lines) <= width)
            return ok, font, fm, lines

        lo, hi = 8, max(8, largest)
        while lo < hi:  # binary search the biggest size that fits
            mid = (lo + hi + 1) // 2
            if attempt(mid)[0]:
                lo = mid
            else:
                hi = mid - 1
        _ok, font, fm, lines = attempt(lo)
        # Even out the lines: the narrowest width that keeps the same number of lines.
        n, lo_w, hi_w = len(lines), width // 3, width
        while lo_w < hi_w:
            mid = (lo_w + hi_w) // 2
            if len(self._wrap(message, fm, mid)) <= n:
                hi_w = mid
            else:
                lo_w = mid + 1
        return self._wrap(message, fm, hi_w), font

    def _layout_message(self, message: str, width: int, avail: int, height: int):
        """Wrapped lines, font, bar height and vertical padding for a message.

        The bar may take SHARE_MIN of ``avail``, growing toward SHARE_MAX until the
        text reaches MSG_MIN of ``height``. Cached, since it runs on every repaint.
        """
        key = (message, width, avail, height)
        if self._msg_layout is not None and self._msg_layout[0] == key:
            return self._msg_layout[1]
        pad_v = int(height * 0.035)
        smallest, largest = int(height * MSG_MIN), max(8, int(height * MSG_MAX))
        steps = int(round((SHARE_MAX - SHARE_MIN) / SHARE_STEP))
        for i in range(steps + 1):
            text_h = int(avail * (SHARE_MIN + i * SHARE_STEP)) - 2 * pad_v
            lines, font = self._fit_message(message, width, text_h, largest)
            if font.pixelSize() >= smallest:
                break
        bar_h = int(font.pixelSize() * LINE_HEIGHT) * len(lines) + 2 * pad_v
        result = (lines, font, bar_h, pad_v)
        self._msg_layout = (key, result)
        return result

    def _paint_test(self, p: QPainter):
        r = self.rect()
        p.setPen(QPen(QColor("#333333"), 1))
        step = max(40, r.width() // 16)
        for x in range(0, r.width(), step):
            p.drawLine(x, 0, x, r.height())
        for y in range(0, r.height(), step):
            p.drawLine(0, y, r.width(), y)
        p.setPen(QPen(QColor("#38bdf8"), 6))
        p.drawRect(r.adjusted(3, 3, -3, -3))
        p.setPen(QPen(QColor("#38bdf8"), 2))
        p.drawLine(r.topLeft(), r.bottomRight())
        p.drawLine(r.topRight(), r.bottomLeft())
        screen = self.screen()
        name = screen_label(screen) if screen else "?"
        info = f"TEST\n{name}\n{r.width()} x {r.height()}"
        box = QRect(r.width() // 4, r.height() // 4, r.width() // 2, r.height() // 2)
        p.fillRect(box, Qt.black)
        p.setFont(fitted_font(info, box, 0.8))
        p.setPen(QColor("#ffffff"))
        p.drawText(box, Qt.AlignCenter, info)
