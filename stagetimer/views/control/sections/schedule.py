"""Schedule: named segments to step through with Previous / Next.

Double-clicking a segment (outside edit mode) jumps straight to it and starts it.

The list is read-only until the operator presses Edit. In edit mode they can
rename a segment, change its time (click hours, minutes or seconds and use the
arrows), drag a segment by its grip to reorder it, add and remove segments.
Save stores the list in ``ctx.schedule`` (the app saves it to the settings file).
"""

from PySide6.QtCore import QPoint, QPointF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ...theme import TEXT_MUTED, repolish
from ...widgets.glass import Card, TimeField
from ...widgets.icons import IconButton
from . import register
from .base import Section

NEW_SEGMENT_SECONDS = 10 * 60


class DragHandle(QWidget):
    """Six-dot grip that reports a drag in global coordinates."""

    pressed = Signal()
    moved = Signal(QPoint)
    released = Signal()

    def __init__(self):
        super().__init__()
        self.setFixedWidth(16)
        self.setCursor(Qt.OpenHandCursor)
        self.setToolTip("Drag to reorder")

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(TEXT_MUTED))
        cx, cy = self.width() / 2, self.height() / 2
        for dx in (-3, 3):
            for dy in (-6, 0, 6):
                p.drawEllipse(QPointF(cx + dx, cy + dy), 1.8, 1.8)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.setCursor(Qt.ClosedHandCursor)
            self.pressed.emit()

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.LeftButton:
            self.moved.emit(event.globalPosition().toPoint())

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.setCursor(Qt.OpenHandCursor)
            self.released.emit()


class ScheduleRow(QFrame):
    """One segment: grip, name, time and a remove button."""

    #: Double-clicked outside edit mode (start this segment).
    activated = Signal()

    def __init__(self, name: str, seconds: int):
        super().__init__()
        self.setObjectName("scheduleRow")
        self.editing = False
        self.grip = DragHandle()

        self.name = QLineEdit(name)
        self.name.setObjectName("scheduleName")
        self.name.setMaxLength(80)

        # Time with painted steppers. They take no focus, so the part of the
        # time the operator clicked stays selected and is stepped.
        self.time = TimeField(seconds)

        self.remove = IconButton("close", TEXT_MUTED, scale=0.4)
        self.remove.setObjectName("scheduleRemove")
        self.remove.setFixedSize(24, 24)
        self.remove.setToolTip("Remove this segment")

        row = QHBoxLayout(self)
        row.setContentsMargins(10, 6, 10, 6)
        row.setSpacing(6)
        row.addWidget(self.grip)
        row.addWidget(self.name, 1)
        row.addWidget(self.time)
        row.addWidget(self.remove)
        self.set_editing(False)

    def set_editing(self, on: bool):
        self.editing = on
        self.setCursor(Qt.ArrowCursor if on else Qt.PointingHandCursor)
        self.setToolTip("" if on else "Double-click to start this segment")
        self.grip.setVisible(on)
        self.remove.setVisible(on)
        self.time.set_editing(on)
        # Outside edit mode clicks go straight through, so nothing can change.
        self.name.setReadOnly(not on)
        self.name.setAttribute(Qt.WA_TransparentForMouseEvents, not on)
        self.time.setAttribute(Qt.WA_TransparentForMouseEvents, not on)
        self.name.setFocusPolicy(Qt.ClickFocus if on else Qt.NoFocus)
        if not on:
            self.name.clearFocus()
        self.name.setProperty("editing", on)
        repolish(self.name)
        if not on:
            self.name.deselect()
            self.name.setCursorPosition(0)

    def set_flag(self, name: str, on: bool):
        if bool(self.property(name)) != on:
            self.setProperty(name, on)
            repolish(self)

    def mouseDoubleClickEvent(self, event):
        if not self.editing and event.button() == Qt.LeftButton:
            self.activated.emit()
            return
        super().mouseDoubleClickEvent(event)

    def value(self) -> dict:
        return {"name": self.name.text(), "seconds": self.time.seconds()}


@register
class ScheduleSection(Section):
    id = "schedule"
    title = "Schedule"
    description = "Named segments. Double-click one, or use Previous / Next, to load and start it"
    default_size = (8, 5)
    min_size = (6, 6)

    def build(self):
        self.editing = False
        self.rows = []
        self.active_row = None
        self._dragging = None

        self.edit_btn = QPushButton("Edit")
        self.edit_btn.setObjectName("corner")
        self.edit_btn.setFocusPolicy(Qt.NoFocus)
        self.edit_btn.clicked.connect(self._toggle_edit)
        # Card like the other sections, with Edit at the right of its title.
        box = self.box = Card(self.title, self.edit_btn)

        self.list_widget = QWidget()
        self.list_widget.setObjectName("scheduleList")
        self.list_layout = QVBoxLayout(self.list_widget)
        self.list_layout.setContentsMargins(0, 0, 0, 0)
        self.list_layout.setSpacing(6)
        self.empty_hint = QLabel("No segments yet. Press Edit to add some.")
        self.empty_hint.setObjectName("hint")
        self.empty_hint.setAlignment(Qt.AlignCenter)
        self.add_btn = QPushButton("+ Add segment")
        self.add_btn.setObjectName("scheduleAdd")
        self.add_btn.setFocusPolicy(Qt.NoFocus)
        self.add_btn.clicked.connect(self._add_row)
        # Rows are inserted above these.
        self.list_layout.addWidget(self.empty_hint)
        self.list_layout.addWidget(self.add_btn)
        self.list_layout.addStretch(1)

        self.scroll = QScrollArea()
        self.scroll.setObjectName("scheduleScroll")
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll.setWidget(self.list_widget)
        self.scroll.viewport().setAutoFillBackground(False)

        self.prev_btn = QPushButton("Previous")
        self.next_btn = QPushButton("Next")
        footer = QHBoxLayout()
        footer.setSpacing(6)
        for b, delta in ((self.prev_btn, -1), (self.next_btn, 1)):
            b.setObjectName("scheduleNav")
            b.setFocusPolicy(Qt.NoFocus)
            b.clicked.connect(lambda _=False, d=delta: self._go(d))
            footer.addWidget(b, 1)

        box.body.addWidget(self.scroll, 1)
        box.body.addLayout(footer)

        self._load_rows()
        self._set_editing(False)
        return box

    # ----- rows ----------------------------------------------------------

    def _load_rows(self):
        for row in self.rows:
            self.list_layout.removeWidget(row)
            row.deleteLater()
        self.rows = []
        for seg in self.ctx.schedule.segments:
            self._insert_row(seg["name"], seg["seconds"])
        idx = self.ctx.schedule.index
        self.active_row = self.rows[idx] if 0 <= idx < len(self.rows) else None

    def _insert_row(self, name: str, seconds: int) -> ScheduleRow:
        row = ScheduleRow(name, seconds)
        row.activated.connect(lambda r=row: self._row_activated(r))
        row.remove.clicked.connect(lambda _=False, r=row: self._remove_row(r))
        row.grip.pressed.connect(lambda r=row: self._drag_start(r))
        row.grip.moved.connect(lambda pos, r=row: self._drag_move(r, pos))
        row.grip.released.connect(lambda r=row: self._drag_end(r))
        self.list_layout.insertWidget(len(self.rows), row)
        self.rows.append(row)
        row.set_editing(self.editing)
        return row

    def _add_row(self):
        row = self._insert_row("New segment", NEW_SEGMENT_SECONDS)
        self._refresh()
        row.name.setFocus()
        row.name.selectAll()
        QTimer.singleShot(0, lambda: self.scroll.ensureWidgetVisible(self.add_btn))

    def _remove_row(self, row: ScheduleRow):
        self.rows.remove(row)
        self.list_layout.removeWidget(row)
        row.deleteLater()
        if self.active_row is row:
            self.active_row = None
        self._refresh()

    # ----- drag to reorder -----------------------------------------------

    def _drag_start(self, row: ScheduleRow):
        self._dragging = row
        row.set_flag("dragging", True)

    def _drag_move(self, row: ScheduleRow, global_pos: QPoint):
        if self._dragging is not row:
            return
        y = self.list_widget.mapFromGlobal(global_pos).y()
        # Slot = how many of the other rows sit above the cursor.
        target = sum(1 for r in self.rows if r is not row and r.geometry().center().y() < y)
        if target != self.rows.index(row):
            self.rows.remove(row)
            self.rows.insert(target, row)
            self.list_layout.removeWidget(row)
            self.list_layout.insertWidget(target, row)
            self.list_layout.activate()
        self.scroll.ensureVisible(0, y, 0, 24)

    def _drag_end(self, row: ScheduleRow):
        self._dragging = None
        row.set_flag("dragging", False)

    # ----- edit / save ---------------------------------------------------

    def _toggle_edit(self):
        if self.editing:
            self._save()
        self._set_editing(not self.editing)

    def _set_editing(self, on: bool):
        self.editing = on
        for row in self.rows:
            row.set_editing(on)
        self.edit_btn.setText("Save" if on else "Edit")
        self.edit_btn.setToolTip("Save your changes" if on else "Change, reorder, add or remove segments")
        self.edit_btn.setProperty("editing", on)
        repolish(self.edit_btn)
        self.add_btn.setVisible(on)
        self._refresh()

    def _save(self):
        self.ctx.schedule.set_segments([row.value() for row in self.rows], self._index())
        self.ctx.status("Schedule saved")

    # ----- navigation ----------------------------------------------------

    def _index(self) -> int:
        return self.rows.index(self.active_row) if self.active_row in self.rows else -1

    def _refresh(self):
        idx = self._index()
        for row in self.rows:
            row.set_flag("active", row is self.active_row)
        self.empty_hint.setVisible(not self.rows and not self.editing)
        self.prev_btn.setEnabled(not self.editing and idx > 0)
        self.next_btn.setEnabled(not self.editing and idx < len(self.rows) - 1)

    def _go(self, delta: int):
        self._start(self._index() + delta)

    def _row_activated(self, row: ScheduleRow):
        if row in self.rows:
            self._start(self.rows.index(row))

    def _start(self, idx: int):
        """Make segment ``idx`` current, load its time and start the countdown."""
        if self.editing or not 0 <= idx < len(self.rows):
            return
        segment = self.ctx.schedule.start(idx)
        if segment is None:
            return
        self.active_row = self.rows[idx]
        self._refresh()
        self.scroll.ensureWidgetVisible(self.active_row)
        self.ctx.status(f"Now: {segment['name']}")
