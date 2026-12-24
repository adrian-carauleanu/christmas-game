# Holly's Snowy Adventure

A Christmas-themed side-scrolling platform game made with Python's built-in
Tkinter graphics library. No extra packages are required to play the desktop
version. A separate Kivy frontend supports Android touch controls.

The current game version is **2.0**, managed in `version.py`. The Android
package version is read from that file by Buildozer.

## Play

On Windows, double-click `HollySnowyAdventure.exe` to play without installing Python.

On Linux, run `dist/HollySnowyAdventure` after building it as described below.

Alternatively, run the source with Python 3:

```text
python game.py
```

Press **Enter** to start. Move with **Left/Right** or **A/D**, and jump with
**Space**, **Up**, or **W**. Collect presents, jump on snowfolk, avoid the gaps,
and reach the flag. Finish all ten levels to complete the adventure; each new
level adds tougher routes, more or faster enemies, and a new winter backdrop.
Later levels introduce gingerbread folk, penguins, reindeer, and hopping
rabbits alongside snowfolk; penguins waddle as they patrol. Your gift total
accumulates across levels, and gifts remain collected after you lose a life.
You have three lives. Press **Enter** to play again after winning or losing; a
new game always starts at level one with a fresh gift total.

Resize or maximize the window, or press **F11** to toggle full screen. Press
**Esc** to leave full screen.

Tkinter is included with most Python installations. On systems where it is
packaged separately, install the operating system's Tkinter package.

## Build the desktop game

On Linux, install Python 3, Tkinter, and the Python virtual environment package
using your distribution's package manager. For example, on Ubuntu:

```text
sudo apt install python3-tk python3-venv
```

Run `./build.sh` from the project folder. On its first run, the script creates
a local `.game-build-venv` environment and installs the free PyInstaller
package; this requires an internet connection. It saves the rebuilt executable
as `dist/HollySnowyAdventure` and creates
`dist/HollySnowyAdventure.desktop` as a launcher with the game icon. Open the
`.desktop` launcher to start the game with its icon; the executable itself
still appears with a generic icon because Linux does not embed icons in ELF
executables. If your file manager asks, allow launching the `.desktop` file.
Keep `game.py`, `world.py`, `icon.ico`, and `icon.png` next to the script.

## Rebuild the Windows executable

After changing the game, install Python on Windows and double-click `build.bat`.
On its first run, the script creates a local `.game-build-venv` environment and
installs the free PyInstaller package; this requires an internet connection.
It saves the rebuilt executable as
`dist\HollySnowyAdventure.exe`, replacing an existing build at that location.
Keep `game.py`, `world.py` and `icon.ico` next to the script. These files are
also needed when running the source on Windows.

## Android

The Android version uses the same game mechanics, with on-screen buttons for
moving and jumping. Tap the screen to start or restart. You can preview it on
your computer after installing Kivy:

```text
python -m pip install -r requirements-android.txt
python main.py
```

### Build a debug APK

Buildozer requires Linux or WSL2. On Windows, install WSL2 with Ubuntu 24.04
from an administrator PowerShell window:

```text
wsl --install -d Ubuntu-24.04
```

Restart if prompted, open Ubuntu, and complete its first-time setup. Install
the Ubuntu 24.04 dependencies from the
[Buildozer installation guide](https://buildozer.readthedocs.io/en/latest/installation/),
including Java 17 and Rust. Also install the virtual environment package:

```text
sudo apt install python3-venv
```

Create a folder in the Ubuntu filesystem and open it in File Explorer:

```text
cd
mkdir -p holly-android
cd holly-android
explorer.exe .
```

Copy `main.py`, `world.py`, `icon.png`, and `buildozer.spec` into that folder.
In the same Ubuntu terminal, install Buildozer and build the APK:

```text
python3 -m venv .android-build-venv
source .android-build-venv/bin/activate
python -m pip install buildozer setuptools cython==0.29.34
buildozer android debug
```

Accept the Android SDK licenses when prompted. The first build downloads the
Android toolchain and can take a while. The debug APK is written to the `bin`
folder; copy it to your device and install it. This project has not yet been
built or tested on an Android device.
