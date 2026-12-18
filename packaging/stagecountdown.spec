# PyInstaller build for Stage Countdown (Windows and macOS).
#
# Run from the repository root:  pyinstaller --noconfirm --clean packaging/stagecountdown.spec
# Output: dist/Stage Countdown/ (Windows) or dist/Stage Countdown.app (macOS).
# Run packaging/make_icons.py first to include the app icon.

import re
import sys
from pathlib import Path

ROOT = Path(SPECPATH).resolve().parent
BUILD = Path(SPECPATH).resolve() / "build"
APP_NAME = "Stage Countdown"
BUNDLE_ID = "io.github.delight-fela-steve.stagecountdown"

VERSION = re.search(
    r'__version__\s*=\s*"([^"]+)"', (ROOT / "stagetimer" / "__init__.py").read_text(encoding="utf-8")
).group(1)

icon = None
if sys.platform == "win32" and (BUILD / "icon.ico").exists():
    icon = str(BUILD / "icon.ico")
elif sys.platform == "darwin" and (BUILD / "icon.icns").exists():
    icon = str(BUILD / "icon.icns")

# Same relative paths as in the source tree, so the Path(__file__) lookups keep working.
datas = [
    (str(ROOT / "stagetimer/views/theme/fonts"), "stagetimer/views/theme/fonts"),
    (str(ROOT / "stagetimer/views/theme/assets"), "stagetimer/views/theme/assets"),
    (str(ROOT / "stagetimer/views/web"), "stagetimer/views/web"),
]

version_file = None
if sys.platform == "win32":
    from PyInstaller.utils.win32.versioninfo import (
        FixedFileInfo, StringFileInfo, StringStruct, StringTable, VarFileInfo, VarStruct, VSVersionInfo,
    )

    nums = tuple(int(n) for n in re.findall(r"\d+", VERSION)[:3]) + (0,)
    info = VSVersionInfo(
        ffi=FixedFileInfo(filevers=nums, prodvers=nums),
        kids=[
            StringFileInfo([StringTable("040904B0", [
                StringStruct("FileDescription", APP_NAME),
                StringStruct("FileVersion", VERSION),
                StringStruct("InternalName", APP_NAME),
                StringStruct("OriginalFilename", f"{APP_NAME}.exe"),
                StringStruct("ProductName", APP_NAME),
                StringStruct("ProductVersion", VERSION),
            ])]),
            VarFileInfo([VarStruct("Translation", [1033, 1200])]),
        ],
    )
    BUILD.mkdir(parents=True, exist_ok=True)
    version_file = str(BUILD / "version_info.txt")
    Path(version_file).write_text(str(info), encoding="utf-8")

a = Analysis(
    [str(ROOT / "main.py")],
    pathex=[str(ROOT)],
    datas=datas,
    hiddenimports=["PySide6.QtMultimedia"],
    excludes=["tkinter"],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=APP_NAME,
    console=False,
    icon=icon,
    version=version_file,
    upx=False,
)

coll = COLLECT(exe, a.binaries, a.datas, name=APP_NAME, upx=False)

if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name=f"{APP_NAME}.app",
        icon=icon,
        bundle_identifier=BUNDLE_ID,
        version=VERSION,
        info_plist={
            "CFBundleName": APP_NAME,
            "CFBundleDisplayName": APP_NAME,
            "CFBundleShortVersionString": VERSION,
            "CFBundleVersion": VERSION,
            "LSMinimumSystemVersion": "12.0",
            "NSHighResolutionCapable": True,
            "NSLocalNetworkUsageDescription": (
                "Stage Countdown serves the timer web view to phones and tablets on your network."
            ),
        },
    )
