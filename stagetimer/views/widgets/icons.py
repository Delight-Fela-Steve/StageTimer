"""Vector-painted icon buttons.

Icons are drawn with QPainterPath instead of unicode glyphs, so they render
solid and crisp at any size and look the same on every machine.
"""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QRadialGradient
from PySide6.QtWidgets import QPushButton


class IconButton(QPushButton):
    """Push button that paints a solid vector icon centred in its frame.

    With ``fill`` set, the button is drawn as a circle of that colour instead of
    the stylesheet frame (``border`` adds a thin ring, ``glow`` a soft halo), and
    only the circle reacts to the mouse.
    """

    def __init__(self, kind: str, color: str = "#f7efe9", scale: float = 0.6, parent=None,
                 fill: str = None, border: str = None, glow: bool = False, diameter: float = 0.72):
        super().__init__(parent)
        self.kind = kind
        self.color = QColor(color)
        self.scale = scale
        self.fill = QColor(fill) if fill else None
        self.border = QColor(border) if border else None
        self.glow = glow
        self.diameter = diameter  # circle size as a share of the smaller side
        self.setFocusPolicy(Qt.NoFocus)
        if self.fill is not None:
            self.setObjectName("round")
            self.setCursor(Qt.PointingHandCursor)
            self.setAttribute(Qt.WA_Hover)

    def set_kind(self, kind: str):
        self.kind = kind
        self.update()

    def set_color(self, color: str):
        self.color = QColor(color)
        self.update()

    def _circle(self) -> QRectF:
        d = min(self.width(), self.height()) * self.diameter
        return QRectF((self.width() - d) / 2, (self.height() - d) / 2, d, d)

    def hitButton(self, pos):
        if self.fill is None:
            return super().hitButton(pos)
        c = self._circle()
        dx, dy = pos.x() - c.center().x(), pos.y() - c.center().y()
        return dx * dx + dy * dy <= (c.width() / 2) ** 2

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if self.fill is None:
            p.end()
            super().paintEvent(event)  # stylesheet frame (background, border, hover)
            p = QPainter(self)
            p.setRenderHint(QPainter.Antialiasing)
            side = min(self.width(), self.height()) * self.scale
        else:
            circle = self._circle()
            if self.glow:
                r = circle.width() / 2
                # Halo fades out before the widget edge, so it is never clipped square.
                outer = min(r * 1.45, min(self.width(), self.height()) / 2 - 1)
                if outer > r:
                    halo = QRadialGradient(circle.center(), outer)
                    c0 = QColor(self.fill)
                    c0.setAlpha(110)
                    c1 = QColor(self.fill)
                    c1.setAlpha(0)
                    halo.setColorAt(r / outer, c0)
                    halo.setColorAt(1.0, c1)
                    p.setPen(Qt.NoPen)
                    p.setBrush(halo)
                    p.drawEllipse(circle.center(), outer, outer)
            fill = QColor(self.fill)
            if self.isDown():
                fill = fill.darker(115)
            elif self.underMouse():
                fill = fill.lighter(108) if fill.alpha() == 255 else QColor(
                    fill.red(), fill.green(), fill.blue(), min(255, fill.alpha() + 18))
            p.setBrush(fill)
            p.setPen(QPen(self.border, 1) if self.border else Qt.NoPen)
            p.drawEllipse(circle)
            side = circle.width() * self.scale
        box = QRectF((self.width() - side) / 2, (self.height() - side) / 2, side, side)
        color = QColor(self.color)
        if self.isDown() and self.fill is None:
            color = color.darker(125)
        getattr(self, f"_paint_{self.kind}")(p, box, color)

    # ----- icon shapes ---------------------------------------------------

    @staticmethod
    def _fill(p: QPainter, path: QPainterPath, color: QColor):
        p.setPen(Qt.NoPen)
        p.setBrush(color)
        p.drawPath(path)

    def _paint_play(self, p, b: QRectF, color):
        # Shifted right a little so the triangle looks optically centred.
        x0 = b.left() + b.width() * 0.14
        path = QPainterPath(QPointF(x0, b.top()))
        path.lineTo(b.right() + b.width() * 0.06, b.center().y())
        path.lineTo(x0, b.bottom())
        path.closeSubpath()
        self._fill(p, path, color)

    def _paint_pause(self, p, b: QRectF, color):
        bar = b.width() * 0.28
        gap = b.width() * 0.2
        x = b.center().x() - gap / 2 - bar
        path = QPainterPath()
        radius = b.width() * 0.06
        path.addRoundedRect(QRectF(x, b.top(), bar, b.height()), radius, radius)
        path.addRoundedRect(QRectF(x + bar + gap, b.top(), bar, b.height()), radius, radius)
        self._fill(p, path, color)

    def _paint_reset(self, p, b: QRectF, color):
        # Thin ring from 9 o'clock round through 6, 3 and 12 to about 10 o'clock,
        # ending in an open corner arrowhead (an anticlockwise "rotate back" icon).
        stroke = b.width() * 0.09
        r = b.width() / 2 - stroke
        c = b.center()
        ring = QRectF(c.x() - r, c.y() - r, 2 * r, 2 * r)
        arc = QPainterPath()
        arc.arcMoveTo(ring, 180)
        arc.arcTo(ring, 180, 334)
        pen = QPen(color, stroke)
        pen.setCapStyle(Qt.RoundCap)
        pen.setJoinStyle(Qt.RoundJoin)
        p.setPen(pen)
        p.setBrush(Qt.NoBrush)
        p.drawPath(arc)
        end = arc.pointAtPercent(1.0)
        corner = QPointF(c.x() - r, end.y())
        size = r * 0.55
        head = QPainterPath(QPointF(corner.x(), corner.y() - size))
        head.lineTo(corner)
        head.lineTo(QPointF(corner.x() + size, corner.y()))
        p.drawPath(head)

    def _paint_up(self, p, b: QRectF, color):
        h = b.height() * 0.6
        y = b.center().y() - h / 2
        path = QPainterPath(QPointF(b.left(), y + h))
        path.lineTo(b.center().x(), y)
        path.lineTo(b.right(), y + h)
        path.closeSubpath()
        self._fill(p, path, color)

    def _paint_down(self, p, b: QRectF, color):
        h = b.height() * 0.6
        y = b.center().y() - h / 2
        path = QPainterPath(QPointF(b.left(), y))
        path.lineTo(b.center().x(), y + h)
        path.lineTo(b.right(), y)
        path.closeSubpath()
        self._fill(p, path, color)

    def _paint_close(self, p, b: QRectF, color):
        pen = QPen(color, max(1.5, b.width() * 0.1))
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        p.drawLine(b.topLeft(), b.bottomRight())
        p.drawLine(b.topRight(), b.bottomLeft())

