"""Shared colours, fonts and the app-wide stylesheet (warm dark "glass" look)."""

from pathlib import Path

from PySide6.QtGui import QColor, QFont, QFontDatabase, QPalette

from ...engine.alerts import LEVEL_DANGER, LEVEL_NORMAL, LEVEL_WARN

_HERE = Path(__file__).parent
FONTS_DIR = _HERE / "fonts"
ASSETS_DIR = _HERE / "assets"
FONT_FILES = (
    "SpaceGrotesk-Regular.ttf",
    "SpaceGrotesk-Medium.ttf",
    "SpaceGrotesk-Bold.ttf",
)

# Font family used everywhere. load_fonts() switches it to the system UI font
# if the bundled files cannot be loaded.
FONT_FAMILY = "Space Grotesk"

# Palette
BASE = "#120b09"  # window background under the glows
SURFACE = "#1c1310"  # solid fallback for plain dialogs and popups
TEXT = "#f7efe9"
TEXT_MUTED = "#c9b8ad"
TEXT_FAINT = "#8d7b71"
ACCENT = "#fbbb7a"  # orange: play button, checkboxes, active schedule row
INK = "#1a120e"  # dark text on white or orange
OK_GREEN = "#4ade80"

# Countdown colour for each engine warning level (see stagetimer.engine.alerts).
# The web view keeps its own copy of these in views/web/index.html.
COLOR_NORMAL = "#ffffff"
COLOR_WARN = "#facc15"
COLOR_DANGER = "#ff3333"
TIMER_COLORS = {
    LEVEL_NORMAL: COLOR_NORMAL,
    LEVEL_WARN: COLOR_WARN,
    LEVEL_DANGER: COLOR_DANGER,
}


def timer_color(level: str) -> str:
    """Colour for an engine warning level ("normal", "warn" or "danger")."""
    return TIMER_COLORS.get(level, COLOR_NORMAL)

CARD_RADIUS = 28


def _url(name: str) -> str:
    return (ASSETS_DIR / name).as_posix()


def build_style() -> str:
    return f"""
QMainWindow {{ background: {BASE}; }}
QDialog {{ background: {SURFACE}; color: {TEXT}; }}
QDialog#glassDialog {{ background: transparent; }}
QMessageBox QLabel {{ color: {TEXT}; font-size: 15px; }}
QLabel {{ color: {TEXT}; }}
QToolTip {{ font-size: 13px; padding: 6px 8px; background: #241813; color: {TEXT};
            border: 1px solid rgba(255, 255, 255, 40); }}

QMenu {{ background: #22160f; color: {TEXT}; border: 1px solid rgba(255, 255, 255, 40);
         padding: 6px; font-size: 14px; }}
QMenu::item {{ padding: 8px 28px 8px 28px; border-radius: 8px; }}
QMenu::item:selected {{ background: rgba(255, 255, 255, 28); }}
QMenu::separator {{ height: 1px; background: rgba(255, 255, 255, 30); margin: 6px 10px; }}

QFrame#card {{
    background: qlineargradient(x1: 0, y1: 0, x2: 0.55, y2: 1,
        stop: 0 rgba(104, 66, 50, 150), stop: 1 rgba(56, 35, 28, 125));
    border: 1px solid rgba(255, 255, 255, 26);
    border-radius: {CARD_RADIUS}px;
}}
QLabel#cardTitle {{ color: {TEXT_MUTED}; }}
QLabel#brand {{ color: {TEXT}; }}
QLabel#brandSub {{ color: {TEXT_MUTED}; font-size: 16px; }}
QLabel#dialogTitle {{ color: {TEXT}; }}
QLabel#hint {{ color: {TEXT_FAINT}; font-size: 13px; }}
QLabel#muted {{ color: {TEXT_MUTED}; font-size: 15px; }}
QLabel#rowLabel {{ color: {TEXT}; font-size: 17px; }}
QLabel#webLabel {{ color: {TEXT_MUTED}; font-size: 14px; }}

QPushButton {{ background: rgba(255, 255, 255, 20); border: 1px solid rgba(255, 255, 255, 26);
               border-radius: 14px; color: {TEXT}; font-size: 16px; padding: 8px 14px; }}
QPushButton:hover {{ background: rgba(255, 255, 255, 32); border-color: rgba(255, 255, 255, 46); }}
QPushButton:pressed {{ background: rgba(255, 255, 255, 12); }}
QPushButton:checked {{ background: #ffffff; color: {INK}; border-color: #ffffff; }}
QPushButton:disabled {{ color: rgba(247, 239, 233, 90); background: rgba(255, 255, 255, 8);
                        border-color: rgba(255, 255, 255, 14); }}
QPushButton#primary {{ background: #ffffff; color: {INK}; border-color: #ffffff; font-size: 17px; }}
QPushButton#primary:hover {{ background: #f3ebe6; }}
QPushButton#primary:pressed {{ background: #ddd2cb; }}
QPushButton#primary[active="true"] {{ background: rgba(251, 187, 122, 30); color: {ACCENT};
                                      border-color: {ACCENT}; }}
QPushButton#mode {{ text-align: left; padding-left: 20px; font-size: 17px; }}
QPushButton#mode[dense="true"] {{ font-size: 15px; padding-top: 0; padding-bottom: 0; border-radius: 10px; }}
QPushButton#mode[narrow="true"] {{ text-align: center; padding-left: 6px; padding-right: 6px; }}
QPushButton#mode[row="true"] {{ text-align: center; padding: 2px 12px; font-size: 14px; }}
QPushButton#primary[compact="true"] {{ font-size: 14px; padding: 4px 12px; }}
QPushButton#preset {{ font-size: 20px; padding: 4px; }}
QPushButton#jog {{ font-size: 17px; }}
QPushButton#jog[narrow="true"] {{ font-size: 15px; padding: 4px 2px; }}
QPushButton#compact {{ padding: 8px 2px; }}  /* several buttons sharing a narrow row */
QPushButton#corner {{ font-size: 13px; padding: 4px 14px; border-radius: 12px; }}
QPushButton#round {{ background: transparent; border: none; padding: 0; }}
QPushButton#closeBtn {{ border-radius: 16px; padding: 0; }}
QPushButton#stepper {{ background: rgba(255, 255, 255, 30); border: none; border-radius: 5px; padding: 0; }}
QPushButton#stepper:hover {{ background: rgba(255, 255, 255, 56); }}

QPlainTextEdit, QLineEdit, QSpinBox, QTimeEdit, QComboBox {{
    background: rgba(0, 0, 0, 70); border: 1px solid rgba(255, 255, 255, 24);
    border-radius: 16px; padding: 8px 14px; color: {TEXT}; font-size: 17px;
    selection-background-color: {ACCENT}; selection-color: {INK};
}}
QPlainTextEdit {{ padding: 12px 14px; font-size: 18px; }}
QPlainTextEdit[compact="true"] {{ padding: 6px 10px; font-size: 14px; }}
QPlainTextEdit:focus, QLineEdit:focus, QSpinBox:focus, QTimeEdit:focus {{
    border-color: rgba(251, 187, 122, 150); }}
QSpinBox::up-button, QSpinBox::down-button {{ width: 0; border: none; }}
QComboBox {{ padding-left: 18px; }}
QComboBox::drop-down {{ border: none; width: 40px; }}
QComboBox::down-arrow {{ image: url({_url("chevron-down.svg")}); width: 16px; height: 16px; }}
QComboBox QAbstractItemView {{ background: #22160f; color: {TEXT}; border: 1px solid rgba(255, 255, 255, 40);
    selection-background-color: rgba(255, 255, 255, 30); selection-color: {TEXT}; outline: 0; padding: 4px; }}

QCheckBox {{ color: {TEXT}; spacing: 14px; font-size: 17px; }}
QCheckBox::indicator {{ width: 22px; height: 22px; border-radius: 6px;
    border: 1px solid rgba(255, 255, 255, 60); background: rgba(0, 0, 0, 60); }}
QCheckBox::indicator:checked {{ background: {ACCENT}; border-color: {ACCENT};
    image: url({_url("check.svg")}); }}

QScrollArea {{ background: transparent; border: none; }}
QScrollBar:vertical {{ background: transparent; width: 8px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: rgba(255, 255, 255, 50); border-radius: 3px; min-height: 30px; }}
QScrollBar:horizontal {{ background: transparent; height: 6px; margin: 0 2px; }}
QScrollBar::handle:horizontal {{ background: rgba(255, 255, 255, 50); border-radius: 3px; min-width: 30px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; width: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}

QListWidget#pills {{ background: transparent; border: none; outline: 0; font-size: 17px; }}
QListWidget#pills::item {{ background: rgba(255, 255, 255, 20); border: 1px solid rgba(255, 255, 255, 26);
    border-radius: 14px; padding: 14px 16px; color: {TEXT}; }}
QListWidget#pills::item:hover {{ background: rgba(255, 255, 255, 32); }}
QListWidget#pills::item:selected {{ background: #ffffff; color: {INK}; border-color: #ffffff; }}
QListWidget#pills::item:disabled {{ color: rgba(247, 239, 233, 110); }}

QLabel#digits {{ font-size: 46px; color: {TEXT}; }}
QLabel#fieldTitle {{ font-size: 14px; color: {TEXT_MUTED}; }}
QLabel#fieldTitle[compact="true"] {{ font-size: 11px; }}
QFrame#field {{ background: rgba(0, 0, 0, 70); border: 1px solid rgba(255, 255, 255, 24); border-radius: 16px; }}
QFrame#field[focus="true"] {{ border-color: rgba(251, 187, 122, 150); }}
QLineEdit#digitEdit, QLineEdit#digitEdit:focus {{ background: transparent; border: none; padding: 0;
    border-radius: 0; }}

QWidget#scheduleList, QWidget#modeRow {{ background: transparent; }}
QPushButton#scheduleAdd {{ font-size: 14px; padding: 8px; border-style: dashed; }}
QPushButton#scheduleRemove {{ background: transparent; border: none; padding: 0; border-radius: 8px; }}
QPushButton#scheduleRemove:hover {{ background: rgba(255, 255, 255, 30); }}
QFrame#scheduleRow {{ background: rgba(255, 255, 255, 18); border: 1px solid rgba(255, 255, 255, 26);
    border-radius: 14px; }}
QFrame#scheduleRow[active="true"] {{ background: rgba(251, 187, 122, 38); border-color: {ACCENT}; }}
QFrame#scheduleRow[dragging="true"] {{ border-color: rgba(255, 255, 255, 120); border-style: dashed; }}
QLineEdit#scheduleName, QTimeEdit#timeField {{ background: transparent; color: {TEXT};
    border: 1px solid transparent; border-radius: 8px; padding: 2px 6px; font-size: 16px; }}
QLineEdit#scheduleName[editing="true"], QTimeEdit#timeField[editing="true"] {{
    background: rgba(0, 0, 0, 80); border-color: rgba(255, 255, 255, 40); }}
"""


STYLE = build_style()


def load_fonts() -> str:
    """Register the bundled Space Grotesk files. Returns the family to use."""
    global FONT_FAMILY
    families = set()
    for name in FONT_FILES:
        font_id = QFontDatabase.addApplicationFont(str(FONTS_DIR / name))
        if font_id >= 0:
            families.update(QFontDatabase.applicationFontFamilies(font_id))
    if "Space Grotesk" not in families:
        FONT_FAMILY = QFontDatabase.systemFont(QFontDatabase.GeneralFont).family()
    return FONT_FAMILY


def font_family() -> str:
    """The font family in use (Space Grotesk, or the fallback once load_fonts() ran)."""
    return FONT_FAMILY


def ui_font(px: int = 15, weight=QFont.Normal) -> QFont:
    font = QFont(FONT_FAMILY)
    font.setPixelSize(px)
    font.setWeight(weight)
    return font


def caps_font(px: int = 13, weight=QFont.Medium, spacing: float = 2.2) -> QFont:
    """Small uppercase, letter-spaced font for card titles and labels."""
    font = ui_font(px, weight)
    font.setCapitalization(QFont.AllUppercase)
    font.setLetterSpacing(QFont.AbsoluteSpacing, spacing)
    return font


def apply_theme(app):
    """Fonts, palette and stylesheet for the whole application."""
    load_fonts()
    app.setStyle("Fusion")
    app.setFont(ui_font(15))
    pal = QPalette()
    for role, color in (
        (QPalette.Window, SURFACE),
        (QPalette.WindowText, TEXT),
        (QPalette.Base, "#1f1511"),
        (QPalette.AlternateBase, "#2a1d17"),
        (QPalette.Text, TEXT),
        (QPalette.Button, "#2a1d17"),
        (QPalette.ButtonText, TEXT),
        (QPalette.Highlight, ACCENT),
        (QPalette.HighlightedText, INK),
        (QPalette.ToolTipBase, "#241813"),
        (QPalette.ToolTipText, TEXT),
        (QPalette.PlaceholderText, TEXT_FAINT),
    ):
        pal.setColor(role, QColor(color))
    app.setPalette(pal)
    app.setStyleSheet(STYLE)


def repolish(widget):
    """Re-apply the stylesheet after a dynamic property change."""
    widget.style().unpolish(widget)
    widget.style().polish(widget)
