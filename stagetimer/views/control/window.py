"""Operator control window: the shell that hosts the sections of the active layout.

The window owns the header row, the Options menu and the keyboard shortcuts.
Everything else on screen is a section (see ``sections/``), placed on a snap
grid by the active layout (see ``layouts/``).
"""

import sys

from PySide6.QtCore import QPoint, Qt, QTimer
from PySide6.QtGui import QAction, QActionGroup, QFont, QGuiApplication, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ... import APP_NAME, __version__
from ..output.window import screen_label
from ..widgets.glass import GlassBackground
from ..widgets.labels import FitWidthLabel
from . import sections
from .layouts import model as layouts
from .layouts.cell_layout import CellLayout
from .sections import SectionContext
from .settings_dialog import SettingsDialog

MARGIN = 24
GAP = 24


class ControlWindow(QMainWindow):
    """Operator window.

    Args:
        engine: the :class:`~stagetimer.engine.Timer`.
        bridge: the :class:`~stagetimer.views.bridge.EngineBridge` whose Qt
            signals tell the window (and its sections) about timer changes.
        output: the fullscreen :class:`~stagetimer.views.output.window.OutputWindow`.
        sounds, web, settings: the services.
        presets, schedule: the engine's :class:`~stagetimer.engine.Presets` and
            :class:`~stagetimer.engine.Schedule`.
    """

    def __init__(self, engine, bridge, output, sounds, web, settings, presets=None, schedule=None):
        super().__init__()
        self.engine = engine
        self.output = output
        self.sounds = sounds
        self.web = web
        self.settings = settings
        self.setWindowTitle(APP_NAME)
        self.resize(1440, 900)
        self.setMinimumSize(720, 480)

        self.ctx = SectionContext(engine, sounds, output, settings, self._show_status, shell=self,
                                  presets=presets, schedule=schedule)
        self.sounds.enabled = bool(settings["sounds_enabled"])
        self.sections = []
        self.layout_id = None
        self.grid_host = None
        self.status_labels = []

        self._build_shell()

        QShortcut(QKeySequence(Qt.Key_Space), self, self.engine.toggle)
        QShortcut(QKeySequence(Qt.Key_R), self, self.engine.reset)
        QShortcut(QKeySequence("Ctrl+Return"), self, self.ctx.toggle_message)
        QShortcut(QKeySequence("Ctrl+,"), self, self._open_settings)

        bridge.state_changed.connect(self.on_state)
        bridge.running_changed.connect(self.on_running)
        bridge.duration_changed.connect(self.on_duration)

        self.use_layout(settings["default_layout"])

    # ----- shell ---------------------------------------------------------

    def _build_shell(self):
        root = GlassBackground()
        col = QVBoxLayout(root)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(0)

        brand = FitWidthLabel(APP_NAME, 24, QFont.Bold, minimum=14)
        brand.setObjectName("brand")
        sub = FitWidthLabel("Operator control", 16)
        sub.setObjectName("brandSub")
        titles = QVBoxLayout()
        titles.setSpacing(0)
        titles.addWidget(brand)
        titles.addWidget(sub)

        self.web_label = QLabel()
        self.web_label.setObjectName("webLabel")
        self.web_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self._status_timer = QTimer(self)
        self._status_timer.setSingleShot(True)
        self._status_timer.timeout.connect(self._update_web_label)

        self.options_btn = QPushButton("Options")
        self.options_btn.clicked.connect(self._show_options)
        about_btn = QPushButton("About")
        about_btn.clicked.connect(self._about)
        for b in (self.options_btn, about_btn):
            b.setFocusPolicy(Qt.NoFocus)
            b.setMinimumSize(120, 46)
        self._build_options_menu()

        # Header row with the app name, web view address, Options and About.
        # Hidden when the layout has a section that shows these itself (Sidebar).
        self.header = QWidget()
        header = QHBoxLayout(self.header)
        header.setContentsMargins(MARGIN + 6, MARGIN - 4, MARGIN, 4)
        header.setSpacing(12)
        header.addLayout(titles)
        header.addStretch(1)
        header.addWidget(self.web_label)
        header.addSpacing(12)
        header.addWidget(self.options_btn)
        header.addWidget(about_btn)
        col.addWidget(self.header)

        self.grid_slot = QVBoxLayout()
        self.grid_slot.setContentsMargins(0, 0, 0, 0)
        col.addLayout(self.grid_slot, 1)
        self.setCentralWidget(root)

    def _build_options_menu(self):
        self.options_menu = QMenu(self)
        self.screen_menu = self.options_menu.addMenu("Output screen")
        self.screen_menu.aboutToShow.connect(self._populate_screens)

        self.show_output_act = QAction("Show output window", self, checkable=True)
        self.show_output_act.setChecked(self.settings["output_visible"])
        self.show_output_act.toggled.connect(self._toggle_output)
        self.options_menu.addAction(self.show_output_act)
        self.options_menu.addSeparator()

        settings_act = QAction("Settings...\tCtrl+,", self)  # the shortcut itself is a window QShortcut
        settings_act.triggered.connect(self._open_settings)
        self.options_menu.addAction(settings_act)

    def _show_options(self):
        self.show_options(self.options_btn)

    # ----- shell commands for sections (ctx.shell) -------------------------

    def show_options(self, button):
        """Open the Options menu just below ``button``."""
        self.options_menu.exec(button.mapToGlobal(QPoint(0, button.height() + 6)))

    def show_about(self):
        self._about()

    def add_status_label(self, label):
        """Let a section's label show the web view address and status notes too."""
        self.status_labels.append(label)
        self._update_web_label()

    # ----- layouts -------------------------------------------------------

    def use_layout(self, layout_id: str):
        """Switch to a saved layout or a built-in one (Schedule or Preset)."""
        self.apply_layout(layouts.find(self.settings, layout_id))

    def apply_layout(self, layout: dict):
        """Rebuild the window's sections from a layout dict."""
        for sec in self.sections:
            sec.teardown()
        self.sections = []
        if self.grid_host is not None:
            # Hide now: deleteLater only runs once control returns to the event loop.
            self.grid_slot.removeWidget(self.grid_host)
            self.grid_host.hide()
            self.grid_host.deleteLater()

        self.status_labels = [self.web_label]
        host = QWidget()
        grid = CellLayout(layouts.GRID_COLS, layouts.GRID_ROWS, host)
        grid.setSpacing(GAP)
        for item in layouts.validate(layout)["items"]:
            sec = sections.get(item["section"])(self.ctx)
            grid.add_widget(sec.build(), item["x"], item["y"], item["w"], item["h"])
            self.sections.append(sec)
        has_menu = any(sec.hosts_menu for sec in self.sections)
        self.header.setVisible(not has_menu)
        grid.setContentsMargins(MARGIN, MARGIN if has_menu else GAP, MARGIN, MARGIN)
        self._update_web_label()
        self.grid = grid
        self._fit_gap()
        self.grid_slot.addWidget(host)
        self.grid_host = host
        self.layout_id = layout["id"]
        # Keep keyboard focus off the message box, so Space and R work straight away.
        host.setFocusPolicy(Qt.ClickFocus)
        host.setFocus(Qt.OtherFocusReason)

        state = self.engine.snapshot()
        for sec in self.sections:
            sec.on_running(self.engine.running)
            if state:
                sec.on_state(state)

    def _fit_gap(self):
        """Full gaps between cards on large windows, tighter ones on small screens."""
        gap = GAP if self.height() >= 860 and self.width() >= 1360 else 14
        if self.grid.spacing() != gap:
            self.grid.setSpacing(gap)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.grid_host is not None:
            self._fit_gap()

    # ----- event handlers ------------------------------------------------

    def on_state(self, state: dict):
        for sec in self.sections:
            sec.on_state(state)

    def on_running(self, running: bool):
        for sec in self.sections:
            sec.on_running(running)

    def on_duration(self, seconds: int):
        for sec in self.sections:
            sec.on_duration(seconds)

    def _populate_screens(self):
        self.screen_menu.clear()
        group = QActionGroup(self.screen_menu)
        current = self.settings["output_screen"]
        auto = QAction("Auto (first external screen)", self.screen_menu, checkable=True)
        auto.setChecked(current is None)
        auto.triggered.connect(lambda: self._choose_screen(None))
        group.addAction(auto)
        self.screen_menu.addAction(auto)
        primary = QGuiApplication.primaryScreen()
        for s in QGuiApplication.screens():
            g = s.geometry()
            label = f"{screen_label(s)}  {g.width()}x{g.height()}"
            if s is primary:
                label += "  [primary]"
            act = QAction(label, self.screen_menu, checkable=True)
            act.setChecked(current == s.name())
            act.triggered.connect(lambda _=False, n=s.name(): self._choose_screen(n))
            group.addAction(act)
            self.screen_menu.addAction(act)

    def _choose_screen(self, name):
        self.settings["output_screen"] = name
        self.output.place()

    def _toggle_output(self, on: bool):
        self.settings["output_visible"] = on
        self.output.place()

    def _open_settings(self):
        SettingsDialog(self).exec()

    def _set_status_text(self, text: str):
        for label in self.status_labels:
            label.setText(text)

    def _show_status(self, text: str, ms: int = 2000):
        """Briefly show a note where the web view address normally is."""
        self._set_status_text(text)
        self._status_timer.start(ms)

    def _update_web_label(self):
        if self.web.error:
            self._set_status_text(f"Web view unavailable: {self.web.error}")
        else:
            self._set_status_text(f"Web view · {self.web.url.removeprefix('http://')}")

    def _about(self):
        mod = "Cmd" if sys.platform == "darwin" else "Ctrl"
        QMessageBox.information(
            self, "About",
            f"{APP_NAME}\nVersion {__version__}\n\n"
            f"Space: start / pause\nR: reset\n{mod}+Enter: send / clear message\n"
            f"{mod}+,: settings\n\n"
            f"Presets: click to load, Edit to change them, or {mod}-click to store the current duration.\n\n"
            f"Web view: {self.web.url}",
        )

    def closeEvent(self, event):
        if self.engine.running:
            answer = QMessageBox.question(
                self, "Quit", "The timer is still running. Quit anyway?",
            )
            if answer != QMessageBox.Yes:
                event.ignore()
                return
        for sec in self.sections:
            sec.teardown()
        self.output.close()
        event.accept()
