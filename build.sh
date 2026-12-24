#!/usr/bin/env bash
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$SCRIPT_DIR"

for required_file in game.py world.py icon.ico icon.png; do
    if [ ! -f "$required_file" ]; then
        echo "$required_file was not found in this folder." >&2
        echo "Build failed." >&2
        exit 1
    fi
done

if ! command -v python3 >/dev/null 2>&1; then
    echo "Python 3 was not found. Install Python 3 and make sure it is on PATH." >&2
    echo "Build failed." >&2
    exit 1
fi

BUILD_PYTHON="$SCRIPT_DIR/.game-build-venv/bin/python"
if [ ! -x "$BUILD_PYTHON" ]; then
    echo "Creating a local build environment..."
    if ! python3 -m venv "$SCRIPT_DIR/.game-build-venv"; then
        echo "Could not create the build environment." >&2
        echo "Build failed." >&2
        exit 1
    fi
fi

if ! "$BUILD_PYTHON" -m PyInstaller --version >/dev/null 2>&1; then
    echo "Installing PyInstaller in the local build environment..."
    if ! "$BUILD_PYTHON" -m pip install pyinstaller; then
        echo "Could not install PyInstaller. Check your internet connection." >&2
        echo "Build failed." >&2
        exit 1
    fi
fi

if ! "$BUILD_PYTHON" -m PyInstaller --noconfirm --onefile --windowed \
    --name HollySnowyAdventure --add-data "icon.ico:." --add-data "icon.png:." game.py; then
    echo "Build failed." >&2
    exit 1
fi

if ! python3 - "$SCRIPT_DIR" <<'PY'
from pathlib import Path
import shutil
import sys

dist = Path(sys.argv[1]) / "dist"
executable = (dist / "HollySnowyAdventure").resolve()
icon = (dist / "icon.png").resolve()
launcher = dist / "HollySnowyAdventure.desktop"

def desktop_exec_escape(value):
    return (value.replace("\\", "\\\\")
            .replace('"', '\\"')
            .replace("`", "\\`")
            .replace("$", "\\$")
            .replace("%", "%%"))

shutil.copy2(Path(sys.argv[1]) / "icon.png", icon)
launcher.write_text(
    "[Desktop Entry]\n"
    "Type=Application\n"
    "Name=Holly's Snowy Adventure\n"
    f'Exec="{desktop_exec_escape(str(executable))}"\n'
    f"Icon={icon}\n"
    "Terminal=false\n"
    "Categories=Game;\n",
    encoding="utf-8",
)
launcher.chmod(0o755)
PY
then
    echo "Could not create the Linux desktop launcher." >&2
    exit 1
fi

echo
echo "Build complete: dist/HollySnowyAdventure"
echo "Launch with its icon: dist/HollySnowyAdventure.desktop"
