"""Start-up check for packaged builds.

Set STAGETIMER_SELF_TEST to a file path and start the app: it builds its windows as
usual, writes a JSON report to that file and exits with code 0 if everything loaded,
or 1 if something is missing. The release workflow runs this on every installer build,
so a build that is missing control sections, fonts, sounds or the web view page fails
there instead of on a user's machine.
"""

import json
import os
from pathlib import Path

from PySide6.QtCore import QtMsgType, QTimer, qInstallMessageHandler

ENV_VAR = "STAGETIMER_SELF_TEST"

_qt_warnings = []


def requested() -> Path | None:
    """The report path if a self-test was asked for, else None."""
    value = os.environ.get(ENV_VAR)
    return Path(value) if value else None


def capture_qt_warnings():
    """Record Qt warnings (for example a missing multimedia backend) for the report."""

    def handler(kind, _context, message):
        if kind in (QtMsgType.QtWarningMsg, QtMsgType.QtCriticalMsg, QtMsgType.QtFatalMsg):
            _qt_warnings.append(message)

    qInstallMessageHandler(handler)


def schedule(app, report_path: Path, control, sounds, web):
    """Write the report and quit once the event loop has run for a moment."""

    def finish():
        from .views.control import sections
        from .views.theme import theme
        from .services.web_server import FONTS_DIR, PAGE_PATH

        from .services.sounds import QMediaDevices, output_format

        effects = sounds._effects
        outputs = [d.description() for d in QMediaDevices.audioOutputs()] if QMediaDevices else []
        checks = {
            "sections_available": sorted(sections.all_sections()),
            "sections_placed": [sec.id for sec in control.sections],
            "font_family": theme.font_family(),
            "sound_effects": {name: effect.status().name for name, effect in effects.items()},
            "audio_outputs": outputs,
            "sound_format": list(output_format()),
            "web_error": web.error,
            "web_page": PAGE_PATH.exists(),
            "web_fonts": FONTS_DIR.exists(),
            "qt_warnings": _qt_warnings,
        }
        problems = []
        if not checks["sections_available"]:
            problems.append("no control sections were found")
        if not checks["sections_placed"]:
            problems.append("the control window has no sections")
        if checks["font_family"] != "Space Grotesk":
            problems.append("the bundled font did not load")
        if not effects:
            problems.append("alert sounds are unavailable (QtMultimedia missing)")
        # Machines without any audio output (such as CI runners) cannot load sounds;
        # there the check only confirms QtMultimedia is bundled.
        sound_error = any(status == "Error" for status in checks["sound_effects"].values())
        if sound_error and outputs:
            problems.append("an alert sound failed to load")
        checks["sound_check"] = "ran" if outputs else "skipped: no audio output on this machine"
        if any("backend" in w.lower() for w in _qt_warnings):
            problems.append("no multimedia backend")
        if checks["web_error"]:
            problems.append(f"web view failed: {checks['web_error']}")
        if not checks["web_page"]:
            problems.append("web view page is missing")
        checks["problems"] = problems
        report_path.write_text(json.dumps(checks, indent=2), encoding="utf-8")
        app.exit(1 if problems else 0)

    # Give the sound effects time to load their files before checking them.
    QTimer.singleShot(1500, finish)
