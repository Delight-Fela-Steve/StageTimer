"""Builds the app: creates the engine, the services and the views, and wires them together.

This is the only module that knows about all three layers. Read it top to
bottom to see how the app fits together:

1. services: load the settings, prepare the sounds
2. engine:   the timer, presets and schedule, configured from the settings
3. persistence: engine changes are saved back to the settings
4. views:    the Qt bridge, the output window and the operator window
"""

import sys

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from . import APP_NAME, __version__, self_test
from .engine import Presets, Schedule, Timer, TimerConfig
from .services.settings import Settings
from .services.sounds import SoundPlayer
from .services.web_server import WebServer
from .views.bridge import EngineBridge
from .views.control.window import ControlWindow
from .views.output.window import OutputWindow
from .views.theme import apply_theme
from .views.theme.theme import ASSETS_DIR


def save_engine_changes(settings, timer, presets, schedule):
    """Write engine changes to the settings file (the engine itself never saves)."""
    timer.on("duration_changed", lambda seconds: settings.__setitem__("duration", seconds))
    presets.on("changed", lambda values: settings.__setitem__("presets", values))

    def save_schedule(segments, index):
        settings.data["schedule"] = segments
        settings["schedule_index"] = index  # assignment saves the file

    schedule.on("changed", save_schedule)


def run():
    report_path = self_test.requested()
    if report_path:
        self_test.capture_qt_warnings()
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(__version__)
    icon_path = ASSETS_DIR / "app-icon.png"
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))
    apply_theme(app)

    # 1. Services
    settings = Settings()
    sounds = SoundPlayer()

    # 2. Engine
    timer = Timer(TimerConfig.from_mapping(settings), duration=settings["duration"])
    presets = Presets(timer, settings["presets"])
    schedule = Schedule(timer, settings["schedule"], settings["schedule_index"])

    # 3. Persistence
    save_engine_changes(settings, timer, presets, schedule)

    web = WebServer(timer, settings["web_port"])
    web.start()

    # 4. Views
    bridge = EngineBridge(timer)
    output = OutputWindow(settings)
    bridge.state_changed.connect(output.update_state)
    bridge.threshold_crossed.connect(sounds.play)
    control = ControlWindow(timer, bridge, output, sounds, web, settings, presets=presets, schedule=schedule)
    output.update_state(timer.snapshot())

    control.show()
    output.place()
    control.raise_()
    control.activateWindow()

    if report_path:
        self_test.schedule(app, report_path, control, sounds, web)
    code = app.exec()
    web.stop()
    settings.save()
    sys.exit(code)
