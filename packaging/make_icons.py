"""Turn the app icon PNG into the .ico (Windows) and .icns (macOS) files the build uses.

Source: stagetimer/views/theme/assets/app-icon.png (square, ideally 1024x1024).
Output: packaging/build/icon.ico and packaging/build/icon.icns.
Without the PNG this prints a notice and exits normally, and the build uses
PyInstaller's default icon.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "stagetimer" / "views" / "theme" / "assets" / "app-icon.png"
OUT = ROOT / "packaging" / "build"


def main():
    if not SOURCE.exists():
        print(f"No icon at {SOURCE.relative_to(ROOT)}; building with the default icon.")
        return
    from PIL import Image

    OUT.mkdir(parents=True, exist_ok=True)
    img = Image.open(SOURCE).convert("RGBA")
    if img.width != img.height:
        raise SystemExit(f"{SOURCE.name} must be square, got {img.width}x{img.height}")
    if img.width < 1024:
        print(f"Warning: {SOURCE.name} is {img.width}px; 1024px gives the sharpest macOS icon.")
    img.save(OUT / "icon.ico", sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)])
    img.resize((1024, 1024), Image.LANCZOS).save(OUT / "icon.icns")
    print(f"Wrote {OUT / 'icon.ico'} and {OUT / 'icon.icns'}")


if __name__ == "__main__":
    main()
