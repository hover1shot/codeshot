import sys
from pathlib import Path

FONT_FILENAME = "JetBrainsMono-Regular.ttf"
FONT_FAMILY = "JetBrains Mono"


def get_assets_dir() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / "assets"
    return Path(__file__).resolve().parent.parent / "assets"


def get_font_path() -> Path:
    font_path = get_assets_dir() / FONT_FILENAME
    if not font_path.is_file():
        raise FileNotFoundError(f"Font not found: {font_path}")
    return font_path
