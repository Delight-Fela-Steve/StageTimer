"""Settings window: timer behaviour, control layout and web view."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractSpinBox,
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox,
)

from ...engine import TimerConfig
from ..widgets.glass import Card, GlassDialog
from .layouts import model as layouts
from .layouts.editor import LayoutEditor


def _row(label: str, field, unit: str = ""):
    row = QHBoxLayout()
    row.setSpacing(14)
    text = QLabel(label)
    text.setObjectName("rowLabel")
    row.addWidget(text)
    row.addStretch(1)
    row.addWidget(field)
    if unit:
        u = QLabel(unit)
        u.setObjectName("muted")
        u.setFixedWidth(14)
        row.addWidget(u)
    return row


class SettingsDialog(GlassDialog):
    """Edits a copy of the settings. Nothing changes until OK is pressed."""

    def __init__(self, window):
        super().__init__("Settings", window)
        self.control = window
        self.settings = window.settings
        self.setMinimumWidth(780)

        # Timer
        self.warn = QSpinBox()
        self.danger = QSpinBox()
        for box in (self.warn, self.danger):
            box.setRange(0, 3600)
        self.warn.setValue(self.settings["warn_seconds"])
        self.danger.setValue(self.settings["danger_seconds"])
        self.overtime = QCheckBox("Keep running past zero (negative overtime)")
        self.overtime.setChecked(self.settings["allow_overtime"])
        self.flash = QCheckBox("Flash at zero")
        self.flash.setChecked(self.settings["flash_at_zero"])
        timer = Card("Timer")
        timer.body.addLayout(_row("Amber at or below", self.warn, "s"))
        timer.body.addLayout(_row("Red at or below", self.danger, "s"))
        timer.body.addWidget(self.overtime)
        timer.body.addWidget(self.flash)

        # Control layout
        self.layout_combo = QComboBox()
        self.layout_combo.setMinimumHeight(54)
        customize = QPushButton("Customize layouts\u2026")
        customize.setMinimumHeight(54)
        customize.clicked.connect(self._customize)
        layout_box = Card("Control layout")
        row = QHBoxLayout()
        row.setSpacing(12)
        row.addWidget(self.layout_combo, 1)
        row.addWidget(customize)
        layout_box.body.addLayout(row)
        self._fill_layouts(window.layout_id)

        # Web view
        self.port = QSpinBox()
        self.port.setRange(1024, 65535)
        self.port.setValue(self.settings["web_port"])
        for box in (self.warn, self.danger, self.port):
            box.setFixedWidth(150)
            box.setMinimumHeight(54)
            box.setButtonSymbols(QAbstractSpinBox.NoButtons)
        note = QLabel("A new port takes effect after restarting the app.")
        note.setObjectName("muted")
        web = Card("Web view")
        web.body.addLayout(_row("Port", self.port))
        web.body.addWidget(note)

        cancel = QPushButton("Cancel")
        ok = QPushButton("OK")
        ok.setObjectName("primary")
        ok.setDefault(True)
        for b in (cancel, ok):
            b.setMinimumSize(120, 54)
        cancel.clicked.connect(self.reject)
        ok.clicked.connect(self._apply)
        buttons = QHBoxLayout()
        buttons.addStretch(1)
        buttons.addWidget(cancel)
        buttons.addWidget(ok)

        self.body.addWidget(timer)
        self.body.addWidget(layout_box)
        self.body.addWidget(web)
        self.body.addLayout(buttons)
        ok.setFocus(Qt.OtherFocusReason)  # no field starts highlighted

    def _fill_layouts(self, select_id: str):
        self.layout_combo.clear()
        for lay in [layouts.DEFAULT_LAYOUT] + list(self.settings["layouts"]):
            self.layout_combo.addItem(layouts.label(lay, self.settings["default_layout"]), lay["id"])
        index = self.layout_combo.findData(select_id)
        self.layout_combo.setCurrentIndex(max(0, index))

    def _customize(self):
        # The editor saves on its own (Save & Use), so refresh the list afterwards.
        LayoutEditor(self.control.ctx, self.control).exec()
        self._fill_layouts(self.control.layout_id)

    def _apply(self):
        s = self.settings
        s["warn_seconds"] = self.warn.value()
        s["danger_seconds"] = self.danger.value()
        s["allow_overtime"] = self.overtime.isChecked()
        s["flash_at_zero"] = self.flash.isChecked()
        s["web_port"] = self.port.value()
        layout_id = self.layout_combo.currentData()
        if layout_id and layout_id != self.control.layout_id:
            self.control.use_layout(layout_id)
        self.control.engine.configure(TimerConfig.from_mapping(s))
        self.accept()
