import os
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = ROOT_DIR / "assets"
FONT_FILE = ASSETS_DIR / "JetBrainsMono-Regular.ttf"
ENTRYPOINT = ROOT_DIR / "main.py"
BINARY_NAME = "codeshot.exe" if sys.platform.startswith("win") else "codeshot"


def build() -> int:
    if not FONT_FILE.is_file():
        print(f"Missing font: {FONT_FILE}", file=sys.stderr)
        return 1

    if not ENTRYPOINT.is_file():
        print(f"Missing entrypoint: {ENTRYPOINT}", file=sys.stderr)
        return 1

    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--onefile",
        "--clean",
        "--noconfirm",
        "--name",
        "codeshot",
        "--collect-submodules",
        "pygments",
        "--add-data",
        f"{ASSETS_DIR}{os.pathsep}assets",
        str(ENTRYPOINT),
    ]

    print("Building codeshot binary...")
    result = subprocess.run(command, cwd=ROOT_DIR, check=False)
    if result.returncode != 0:
        print(f"Build failed with exit code {result.returncode}", file=sys.stderr)
        return result.returncode

    binary_path = ROOT_DIR / "dist" / BINARY_NAME
    if not binary_path.is_file():
        print(f"Binary not found: {binary_path}", file=sys.stderr)
        return 1

    size_mb = binary_path.stat().st_size / (1024 * 1024)
    print(f"Built {binary_path} ({size_mb:.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(build())
