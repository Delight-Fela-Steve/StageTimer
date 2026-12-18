"""A layout that places widgets on exact grid cells.

Unlike QGridLayout, column and row sizes never depend on the widgets' size
hints: a section spanning 8 of 24 columns always gets a third of the width,
so the control window matches what the layout editor shows.
"""

from PySide6.QtCore import QRect, QSize
from PySide6.QtWidgets import QLayout, QWidgetItem


class CellLayout(QLayout):
    def __init__(self, cols: int, rows: int, parent=None):
        super().__init__(parent)
        self.cols = cols
        self.rows = rows
        self._items = []  # [(QLayoutItem, x, y, w, h)]

    def add_widget(self, widget, x: int, y: int, w: int, h: int):
        self.addChildWidget(widget)
        self._items.append((QWidgetItem(widget), x, y, w, h))
        self.invalidate()

    # ----- QLayout interface ---------------------------------------------

    def addItem(self, item):
        self._items.append((item, 0, 0, 1, 1))

    def count(self):
        return len(self._items)

    def itemAt(self, index):
        return self._items[index][0] if 0 <= index < len(self._items) else None

    def takeAt(self, index):
        if 0 <= index < len(self._items):
            return self._items.pop(index)[0]
        return None

    def sizeHint(self):
        return QSize(1200, 600)

    def minimumSize(self):
        m = self.contentsMargins()
        return QSize(m.left() + m.right(), m.top() + m.bottom())

    def setGeometry(self, rect: QRect):
        super().setGeometry(rect)
        area = self.contentsRect()
        gap = self.spacing()
        # Cell edges in px, so neighbouring sections share exact boundaries.
        xs = [area.x() + round(c * (area.width() + gap) / self.cols) for c in range(self.cols + 1)]
        ys = [area.y() + round(r * (area.height() + gap) / self.rows) for r in range(self.rows + 1)]
        for item, x, y, w, h in self._items:
            left, top = xs[x], ys[y]
            right, bottom = xs[x + w] - gap, ys[y + h] - gap
            item.setGeometry(QRect(left, top, max(0, right - left), max(0, bottom - top)))
