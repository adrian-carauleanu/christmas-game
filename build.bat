@echo off
setlocal
cd /d "%~dp0"

if not exist "game.py" (
    echo game.py was not found in this folder.
    goto failed
)
if not exist "world.py" (
    echo world.py was not found next to this script.
    goto failed
)
if not exist "icon.ico" (
    echo icon.ico was not found in this folder.
    goto failed
)

set "BUILD_PYTHON=%~dp0.game-build-venv\Scripts\python.exe"
if not exist "%BUILD_PYTHON%" (
    python --version >nul 2>&1
    if errorlevel 1 (
        echo Python was not found. Install Python and add it to PATH.
        goto failed
    )
    echo Creating a local build environment...
    python -m venv "%~dp0.game-build-venv"
    if errorlevel 1 (
        echo Could not create the build environment.
        goto failed
    )
)

"%BUILD_PYTHON%" -m PyInstaller --version >nul 2>&1
if errorlevel 1 (
    echo Installing PyInstaller in the local build environment...
    "%BUILD_PYTHON%" -m pip install pyinstaller
    if errorlevel 1 (
        echo Could not install PyInstaller. Check your internet connection.
        goto failed
    )
)

"%BUILD_PYTHON%" -m PyInstaller --noconfirm --onefile --windowed --name HollySnowyAdventure --icon icon.ico --add-data "icon.ico;." game.py
if errorlevel 1 goto failed

echo.
echo Build complete: dist\HollySnowyAdventure.exe
pause
exit /b 0

:failed
echo.
echo Build failed.
pause
exit /b 1
