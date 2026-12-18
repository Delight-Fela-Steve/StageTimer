"""Drag-and-drop editor for control window layouts."""

import copy

from PySide6.QtCore import QLineF, QMimeData, QPoint, QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QFontMetrics, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ...theme import ACCENT, TEXT, TEXT_FAINT, TEXT_MUTED, ui_font
from ...widgets.glass import Card, GlassDialog
from .. import sections
from . import model as layouts

MIME = "application/x-countdown-section"
EDGE = 8  # px from a tile edge that grabs it for resizing
GRIP = 8  # size of the drawn resize handles in px
CLOSE = 22  # remove button size in px
INSET = 6  # half the gap between neighbouring tiles
RADIUS = 22
VALID = QColor(74, 222, 128, 70)
INVALID = QColor(255, 51, 51, 70)


class GridCanvas(QWidget):
    """Snap grid where section tiles are moved, resized, removed and dropped."""

    changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.items = []
        self.read_only = True
        self.selected = None
        self.hover = None  # tile under the mouse, shows its resize handles
        self.drag = None  # {"mode": "move"|"resize"|"drop", "item", "offset"|"edges"}
        self.ghost = None  # cell rect dict while dragging
        self.setMouseTracking(True)
        self.setAcceptDrops(True)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setMinimumSize(560, 380)

    def set_layout(self, items: list, read_only: bool):
        self.items = items
        self.read_only = read_only
        self.selected = None
        self.hover = None
        self.drag = None
        self.ghost = None
        self.update()

    # ----- geometry ------------------------------------------------------

    def _cell(self):
        return (self.width() - 1) / layouts.GRID_COLS, (self.height() - 1) / layouts.GRID_ROWS

    def _rect(self, item) -> QRectF:
        cw, ch = self._cell()
        return QRectF(item["x"] * cw, item["y"] * ch, item["w"] * cw, item["h"] * ch)

    def _cell_at(self, pos: QPoint):
        cw, ch = self._cell()
        return int(pos.x() // cw), int(pos.y() // ch)

    def _item_at(self, pos):
        for item in reversed(self.items):
            if self._rect(item).contains(pos):
                return item
        return None

    def _close_rect(self, item) -> QRectF:
        r = self._rect(item).adjusted(INSET, INSET, -INSET, -INSET)
        return QRectF(r.right() - CLOSE - 10, r.top() + 10, CLOSE, CLOSE)

    def _edges_at(self, item, pos) -> str:
        """Which edges of the tile the point is on: any of "l", "r", "t", "b" ("" = body)."""
        r = self._rect(item)
        edges = ""
        if pos.x() - r.left() <= EDGE:
            edges += "l"
        elif r.right() - pos.x() <= EDGE:
            edges += "r"
        if pos.y() - r.top() <= EDGE:
            edges += "t"
        elif r.bottom() - pos.y() <= EDGE:
            edges += "b"
        return edges

    @staticmethod
    def _resize_cursor(edges: str):
        if edges in ("lt", "rb"):
            return Qt.SizeFDiagCursor
        if edges in ("rt", "lb"):
            return Qt.SizeBDiagCursor
        if edges in ("l", "r"):
            return Qt.SizeHorCursor
        return Qt.SizeVerCursor

    @staticmethod
    def _clamp(v, lo, hi):
        return max(lo, min(hi, v))

    def _fits(self, ghost, ignore=None):
        return layouts.fits(ghost, [i for i in self.items if i is not ignore])

    # ----- mouse ---------------------------------------------------------

    def mousePressEvent(self, event):
        if self.read_only or event.button() != Qt.LeftButton:
            return
        pos = event.position()
        item = self._item_at(pos)
        self.selected = item
        if item is None:
            self.update()
            return
        if self._close_rect(item).contains(pos):
            self.remove(item)
            return
        edges = self._edges_at(item, pos)
        if edges:
            self.drag = {"mode": "resize", "item": item, "edges": edges}
            self.setCursor(self._resize_cursor(edges))
        else:
            cx, cy = self._cell_at(pos.toPoint())
            self.drag = {"mode": "move", "item": item, "offset": (cx - item["x"], cy - item["y"])}
            self.setCursor(Qt.ClosedHandCursor)
        self.ghost = dict(item)
        self.update()

    def mouseMoveEvent(self, event):
        pos = event.position()
        if self.drag is None:
            self._hover_cursor(pos)
            return
        item = self.drag["item"]
        cx, cy = self._cell_at(pos.toPoint())
        g = dict(item)
        if self.drag["mode"] == "move":
            ox, oy = self.drag["offset"]
            g["x"] = self._clamp(cx - ox, 0, layouts.GRID_COLS - item["w"])
            g["y"] = self._clamp(cy - oy, 0, layouts.GRID_ROWS - item["h"])
        else:
            g = self._resized(item, self.drag["edges"], pos)
        if g != self.ghost:
            self.ghost = g
            self.update()

    def _resized(self, item, edges: str, pos) -> dict:
        """The tile with the dragged edges snapped to the grid line nearest the mouse."""
        cw, ch = self._cell()
        min_w, min_h = sections.get(item["section"]).min_size
        left, top = item["x"], item["y"]
        right, bottom = left + item["w"], top + item["h"]
        gx, gy = round(pos.x() / cw), round(pos.y() / ch)
        if "l" in edges:
            left = self._clamp(gx, 0, right - min_w)
        if "r" in edges:
            right = self._clamp(gx, left + min_w, layouts.GRID_COLS)
        if "t" in edges:
            top = self._clamp(gy, 0, bottom - min_h)
        if "b" in edges:
            bottom = self._clamp(gy, top + min_h, layouts.GRID_ROWS)
        return dict(item, x=left, y=top, w=right - left, h=bottom - top)

    def mouseReleaseEvent(self, event):
        if self.drag is None:
            return
        item = self.drag["item"]
        if self.ghost and self._fits(self.ghost, ignore=item) and self.ghost != item:
            item.update(self.ghost)
            self.changed.emit()
        self.drag = None
        self.ghost = None
        self._hover_cursor(event.position())
        self.update()

    def _hover_cursor(self, pos):
        if self.read_only:
            self.unsetCursor()
            return
        item = self._item_at(pos)
        if item is not self.hover:
            self.hover = item
            self.update()
        if item is None:
            self.unsetCursor()
        elif self._close_rect(item).contains(pos):
            self.setCursor(Qt.PointingHandCursor)
        elif self._edges_at(item, pos):
            self.setCursor(self._resize_cursor(self._edges_at(item, pos)))
        else:
            self.setCursor(Qt.OpenHandCursor)

    def leaveEvent(self, _event):
        if self.hover is not None and self.drag is None:
            self.hover = None
            self.update()

    def keyPressEvent(self, event):
        if not self.read_only and self.selected and event.key() in (Qt.Key_Delete, Qt.Key_Backspace):
            self.remove(self.selected)
        else:
            super().keyPressEvent(event)

    def remove(self, item):
        self.items.remove(item)
        if self.selected is item:
            self.selected = None
        if self.hover is item:
            self.hover = None
        self.changed.emit()
        self.update()

    def add(self, section_id: str, x: int, y: int, w: int, h: int):
        item = {"section": section_id, "x": x, "y": y, "w": w, "h": h}
        self.items.append(item)
        self.selected = item
        self.changed.emit()
        self.update()

    def free_spot(self, section_id: str):
        """First place (top-left first) where the section fits, default size then minimum."""
        cls = sections.get(section_id)
        for w, h in (cls.default_size, cls.min_size):
            for y in range(layouts.GRID_ROWS - h + 1):
                for x in range(layouts.GRID_COLS - w + 1):
                    g = {"x": x, "y": y, "w": w, "h": h}
                    if self._fits(g):
                        return g
        return None

    # ----- drops from the palette ----------------------------------------

    def _drop_ghost(self, event):
        section_id = bytes(event.mimeData().data(MIME)).decode()
        cls = sections.get(section_id)
        w, h = cls.default_size
        cx, cy = self._cell_at(event.position().toPoint())
        g = {
            "section": section_id,
            "x": self._clamp(cx - w // 2, 0, layouts.GRID_COLS - w),
            "y": self._clamp(cy - h // 2, 0, layouts.GRID_ROWS - h),
            "w": w,
            "h": h,
        }
        if not self._fits(g):
            # Shrink to the minimum size at the same spot before giving up.
            mw, mh = cls.min_size
            small = dict(g, x=self._clamp(cx - mw // 2, 0, layouts.GRID_COLS - mw),
                         y=self._clamp(cy - mh // 2, 0, layouts.GRID_ROWS - mh), w=mw, h=mh)
            if self._fits(small):
                g = small
        return g

    def dragEnterEvent(self, event):
        if not self.read_only and event.mimeData().hasFormat(MIME):
            event.acceptProposedAction()

    def dragMoveEvent(self, event):
        if self.read_only or not event.mimeData().hasFormat(MIME):
            return
        self.drag = {"mode": "drop", "item": None}
        self.ghost = self._drop_ghost(event)
        event.acceptProposedAction()
        self.update()

    def dragLeaveEvent(self, _event):
        self.drag = None
        self.ghost = None
        self.update()

    def dropEvent(self, event):
        g = self._drop_ghost(event)
        self.drag = None
        self.ghost = None
        if self._fits(g):
            self.add(g["section"], g["x"], g["y"], g["w"], g["h"])
            event.acceptProposedAction()
        self.update()

    # ----- painting ------------------------------------------------------

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        if self.drag is not None:
            # Faint snap grid while something is being moved, resized or dropped.
            cw, ch = self._cell()
            p.setPen(QPen(QColor(255, 255, 255, 14), 1))
            for c in range(layouts.GRID_COLS + 1):
                p.drawLine(int(c * cw), 0, int(c * cw), int(layouts.GRID_ROWS * ch))
            for r in range(layouts.GRID_ROWS + 1):
                p.drawLine(0, int(r * ch), int(layouts.GRID_COLS * cw), int(r * ch))

        for item in self.items:
            self._paint_tile(p, item)

        if self.ghost is not None:
            ignore = self.drag["item"] if self.drag else None
            ok = self._fits(self.ghost, ignore=ignore)
            r = self._rect(self.ghost).adjusted(INSET, INSET, -INSET, -INSET)
            p.setPen(QPen(QColor(VALID if ok else INVALID).lighter(200), 2, Qt.DashLine))
            p.setBrush(VALID if ok else INVALID)
            p.drawRoundedRect(r, RADIUS, RADIUS)

        if self.read_only:
            path = QPainterPath()
            path.addRoundedRect(QRectF(self.rect()), RADIUS, RADIUS)
            p.fillPath(path, QColor(10, 6, 5, 130))
            p.setPen(QColor(TEXT))
            p.setFont(ui_font(17))
            p.drawText(self.rect(), Qt.AlignCenter,
                       "Built-in layouts can't be changed.\nClick New to make an editable copy.")
        elif not self.items:
            p.setPen(QColor(TEXT_FAINT))
            p.setFont(ui_font(16))
            p.drawText(self.rect(), Qt.AlignCenter, "Drag sections here from the list on the right")

    def _paint_tile(self, p: QPainter, item):
        r = self._rect(item).adjusted(INSET, INSET, -INSET, -INSET)
        cls = sections.get(item["section"])
        moving = self.drag and self.drag.get("item") is item
        selected = item is self.selected
        path = QPainterPath()
        path.addRoundedRect(r, RADIUS, RADIUS)

        grad = QLinearGradient(r.topLeft(), r.bottomRight())
        grad.setColorAt(0.0, QColor(150, 84, 58, 150))
        grad.setColorAt(0.55, QColor(86, 58, 48, 150))
        grad.setColorAt(1.0, QColor(84, 58, 52, 140))
        p.save()
        p.setOpacity(0.45 if moving else 1.0)
        p.fillPath(path, grad)
        p.setPen(QPen(QColor(ACCENT) if selected else QColor(255, 255, 255, 34), 2 if selected else 1))
        p.setBrush(Qt.NoBrush)
        p.drawPath(path)

        # Title on the left, six-dot grip on the right, both vertically centred.
        # Narrow tiles drop the grip and pad less, so the name keeps its room.
        wide = r.width() >= 130
        font = ui_font(17 if wide else 15, QFont.Medium)
        text_rect = r.adjusted(22 if wide else 12, 0, -48 if wide else -10, 0)
        title = cls.title if cls else item["section"]
        title = QFontMetrics(font).elidedText(title, Qt.ElideRight, int(text_rect.width()))
        p.setPen(QColor(TEXT))
        p.setFont(font)
        p.drawText(text_rect, Qt.AlignVCenter | Qt.AlignLeft, title)
        if wide:
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(TEXT_MUTED))
            gx, gy = r.right() - 30, r.center().y()
            for dx in (-3, 3):
                for dy in (-6, 0, 6):
                    p.drawEllipse(QPointF(gx + dx, gy + dy), 1.6, 1.6)
        p.restore()

        if self.read_only or not (selected or item is self.hover):
            return
        c = self._close_rect(item)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 255, 255, 30))
        p.drawEllipse(c)
        p.setPen(QPen(QColor(TEXT), 1.6))
        m = 7
        p.drawLine(QLineF(c.left() + m, c.top() + m, c.right() - m, c.bottom() - m))
        p.drawLine(QLineF(c.right() - m, c.top() + m, c.left() + m, c.bottom() - m))
        # Handles on every corner and edge: drag any of them to resize.
        p.setBrush(QColor(ACCENT if selected else TEXT_MUTED))
        xs = (r.left(), r.center().x(), r.right())
        ys = (r.top(), r.center().y(), r.bottom())
        for i, x in enumerate(xs):
            for j, y in enumerate(ys):
                if i == 1 and j == 1:
                    continue
                if i == 2 and j == 0:
                    continue  # the top-right corner sits next to the remove button
                p.drawEllipse(QPointF(x, y), GRIP / 2, GRIP / 2)


class Palette(QListWidget):
    """Sections that are not on the canvas yet. Drag one onto the canvas."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setDragEnabled(True)
        self.setDragDropMode(QAbstractItemView.DragOnly)
        self.setObjectName("pills")
        self.setSpacing(5)
        self.setDefaultDropAction(Qt.CopyAction)
        self.setSelectionMode(QAbstractItemView.SingleSelection)

    def mimeData(self, items):
        data = QMimeData()
        if items:
            data.setData(MIME, items[0].data(Qt.UserRole).encode())
        return data

    def mimeTypes(self):
        return [MIME]


class LayoutEditor(GlassDialog):
    """Create, edit, rename and delete custom control layouts."""

    def __init__(self, ctx, window):
        super().__init__("Customize control layouts", window, resizable=True, margins=(36, 28, 36, 28))
        self.control = window
        self.ctx = ctx
        self.resize(1360, 860)
        self.setMinimumSize(1100, 680)
        self.custom = [layouts.validate(copy.deepcopy(lay)) for lay in ctx.settings["layouts"]]
        self.builtins = layouts.builtin_layouts()  # Schedule and Preset (read-only)
        self.default_id = ctx.settings["default_layout"]  # the one opened at startup

        # Left: layouts
        self.layout_list = QListWidget()
        self.layout_list.setObjectName("pills")
        self.layout_list.setSpacing(5)
        self.layout_list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.layout_list.setTextElideMode(Qt.ElideRight)
        self.layout_list.currentRowChanged.connect(self._layout_selected)
        self.new_btn = QPushButton("New")
        self.new_btn.setToolTip("Copy the selected layout into a new custom layout")
        self.rename_btn = QPushButton("Rename")
        self.delete_btn = QPushButton("Delete")
        self.set_default_btn = QPushButton("Set as default")
        self.set_default_btn.setToolTip("Open the app with this layout")
        self.new_btn.clicked.connect(self._new)
        self.rename_btn.clicked.connect(self._rename)
        self.delete_btn.clicked.connect(self._delete)
        self.set_default_btn.clicked.connect(self._set_default)
        self.count_lbl = QLabel()
        self.count_lbl.setObjectName("muted")
        self.count_lbl.setWordWrap(True)
        left = Card("Layouts")
        left.setFixedWidth(300)
        left.body.addWidget(self.layout_list, 1)
        left.body.addWidget(self.count_lbl)
        left.body.addSpacing(8)
        for b in (self.new_btn, self.rename_btn, self.delete_btn, self.set_default_btn):
            b.setMinimumHeight(54)
            left.body.addWidget(b)

        # Centre: canvas
        self.canvas = GridCanvas()
        self.canvas.changed.connect(self._refresh_palette)
        centre = Card("Preview \u00b7 drag to move, drag edges to resize")
        centre.body.addWidget(self.canvas, 1)

        # Right: palette
        self.palette = Palette()
        self.palette.itemDoubleClicked.connect(self._palette_double_clicked)
        pal_hint = QLabel("Drag onto the grid, or double-click to place in the first free space.")
        pal_hint.setObjectName("muted")
        pal_hint.setWordWrap(True)
        right = Card("Available sections")
        right.setFixedWidth(300)
        right.body.addWidget(self.palette, 1)
        right.body.addWidget(pal_hint)

        body = QHBoxLayout()
        body.setSpacing(22)
        body.addWidget(left)
        body.addWidget(centre, 1)
        body.addWidget(right)

        hint = QLabel("Click \u00d7 or press Delete to remove a section.")
        hint.setObjectName("muted")
        save = QPushButton("Save && use")
        save.setObjectName("primary")
        save.setToolTip("Save all layouts and switch the control window to the selected one")
        save.setDefault(True)
        cancel = QPushButton("Cancel")
        for b in (cancel, save):
            b.setMinimumSize(130, 54)
        save.clicked.connect(self._save)
        cancel.clicked.connect(self.reject)
        buttons = QHBoxLayout()
        buttons.addWidget(hint)
        buttons.addStretch()
        buttons.addWidget(cancel)
        buttons.addWidget(save)

        self.body.addLayout(body, 1)
        self.body.addLayout(buttons)

        ids = [lay["id"] for lay in self._all()]
        self._fill_list(ids.index(window.layout_id) if window.layout_id in ids else 0)

    # ----- helpers -------------------------------------------------------

    def _all(self):
        return self.builtins + self.custom

    def _current(self):
        row = self.layout_list.currentRow()
        return self._all()[row] if row >= 0 else self.builtins[0]

    def _fill_list(self, select: int):
        self.layout_list.blockSignals(True)
        self.layout_list.clear()
        for lay in self._all():
            self.layout_list.addItem(QListWidgetItem(layouts.label(lay, self.default_id)))
        self.layout_list.blockSignals(False)
        self.layout_list.setCurrentRow(select)
        self._layout_selected(select)

    def _layout_selected(self, row: int):
        if row < 0:
            return
        lay = self._all()[row]
        builtin = layouts.is_builtin(lay)
        self.canvas.set_layout(lay["items"], read_only=builtin)
        self.rename_btn.setEnabled(not builtin)
        self.delete_btn.setEnabled(not builtin)
        self.set_default_btn.setEnabled(lay["id"] != self.default_id)
        full = len(self.custom) >= layouts.MAX_CUSTOM
        self.new_btn.setEnabled(not full)
        self.new_btn.setToolTip(
            f"You can have up to {layouts.MAX_CUSTOM} custom layouts" if full
            else "Copy the selected layout into a new custom layout"
        )
        self.count_lbl.setText(f"{len(self.custom)} of {layouts.MAX_CUSTOM} custom layouts")
        self._refresh_palette()

    def _refresh_palette(self):
        lay = self._current()
        used = {i["section"] for i in lay["items"]}
        self.palette.clear()
        editable = not layouts.is_builtin(lay)
        for sid, cls in sorted(sections.all_sections().items(), key=lambda kv: kv[1].title):
            if sid in used:
                continue
            item = QListWidgetItem(cls.title)
            item.setData(Qt.UserRole, sid)
            item.setToolTip(cls.description)
            if not editable:
                item.setFlags(Qt.NoItemFlags)
            self.palette.addItem(item)

    def _palette_double_clicked(self, item):
        if layouts.is_builtin(self._current()):
            return
        sid = item.data(Qt.UserRole)
        spot = self.canvas.free_spot(sid)
        if spot is None:
            QMessageBox.information(self, "No room", "There is no free space for this section. "
                                    "Make room on the grid first, or drag it to a gap.")
            return
        self.canvas.add(sid, spot["x"], spot["y"], spot["w"], spot["h"])

    def _ask_name(self, title, text=""):
        name, ok = QInputDialog.getText(self, title, "Layout name:", text=text)
        name = name.strip()
        return name if ok and name else None

    # ----- actions -------------------------------------------------------

    def _new(self):
        if len(self.custom) >= layouts.MAX_CUSTOM:
            return
        base = self._current()
        name = self._ask_name("New layout", f"Layout {len(self.custom) + 1}")
        if not name:
            return
        self.custom.append(layouts.new_layout(name, base))
        self._fill_list(len(self._all()) - 1)

    def _rename(self):
        lay = self._current()
        if layouts.is_builtin(lay):
            return
        name = self._ask_name("Rename layout", lay["name"])
        if name:
            lay["name"] = name
            self._fill_list(self.layout_list.currentRow())

    def _delete(self):
        lay = self._current()
        if layouts.is_builtin(lay):
            return
        answer = QMessageBox.question(self, "Delete layout", f"Delete the layout \"{lay['name']}\"?")
        if answer != QMessageBox.Yes:
            return
        row = self.layout_list.currentRow()
        self.custom.remove(lay)
        if lay["id"] == self.default_id:
            self.default_id = layouts.FALLBACK_ID  # back to Schedule
        self._fill_list(min(row, len(self._all()) - 1))

    def _set_default(self):
        self.default_id = self._current()["id"]
        self._fill_list(self.layout_list.currentRow())

    def _save(self):
        lay = self._current()
        if not layouts.is_builtin(lay) and not lay["items"]:
            answer = QMessageBox.question(
                self, "Empty layout",
                "This layout has no sections. The keyboard shortcuts will still work. Use it anyway?",
            )
            if answer != QMessageBox.Yes:
                return
        self.ctx.settings["layouts"] = [layouts.validate(l) for l in self.custom]
        self.ctx.settings["default_layout"] = self.default_id
        self.control.use_layout(lay["id"])
        self.accept()
