@echo off
setlocal enabledelayedexpansion
title AFBR-S20W2VI Control Application - Installer
color 0A

echo ============================================================
echo   AFBR-S20W2VI Control Application - Installer
echo   Version 1.0
echo ============================================================
echo.

REM ---- Check for Administrator privileges ----
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo WARNING: Not running as Administrator.
    echo Some features like creating shortcuts may require elevation.
    echo.
)

REM ---- Determine installation directory ----
set "INSTALL_DIR=%~dp0"
REM Remove trailing backslash
if "%INSTALL_DIR:~-1%"=="\" set "INSTALL_DIR=%INSTALL_DIR:~0,-1%"

echo Installation directory: %INSTALL_DIR%
echo.

REM ---- Check for Python ----
echo [1/5] Checking Python installation...
python --version >nul 2>&1
if %errorLevel% neq 0 (
    echo Python not found. Attempting to install via winget...
    winget install --id Python.Python.3.11 --silent --accept-package-agreements --accept-source-agreements
    if %errorLevel% neq 0 (
        echo.
        echo ERROR: Could not install Python automatically.
        echo Please install Python 3.11 or later from https://www.python.org/downloads/
        echo Make sure to check "Add Python to PATH" during installation.
        echo Then re-run this installer.
        pause
        exit /b 1
    )
    REM Refresh PATH
    call refreshenv >nul 2>&1
    python --version >nul 2>&1
    if %errorLevel% neq 0 (
        echo Please restart this installer after Python is installed.
        pause
        exit /b 1
    )
)

for /f "tokens=*" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo   Found: %PYTHON_VERSION%

REM ---- Check Python version is >= 3.11 ----
python -c "import sys; exit(0) if sys.version_info >= (3,11) else exit(1)" >nul 2>&1
if %errorLevel% neq 0 (
    echo.
    echo ERROR: Python 3.11 or later is required.
    echo Please install a newer version from https://www.python.org/downloads/
    pause
    exit /b 1
)

REM ---- Create virtual environment ----
echo.
echo [2/5] Creating virtual environment...
if exist "%INSTALL_DIR%\.venv" (
    echo   Removing existing virtual environment...
    rmdir /s /q "%INSTALL_DIR%\.venv"
)

python -m venv "%INSTALL_DIR%\.venv"
if %errorLevel% neq 0 (
    echo ERROR: Failed to create virtual environment.
    pause
    exit /b 1
)
echo   Virtual environment created.

REM ---- Install dependencies ----
echo.
echo [3/5] Installing dependencies (this may take a few minutes)...
call "%INSTALL_DIR%\.venv\Scripts\activate.bat"

python -m pip install --upgrade pip --quiet
if %errorLevel% neq 0 (
    echo WARNING: Failed to upgrade pip. Continuing...
)

if exist "%INSTALL_DIR%\requirements.txt" (
    pip install -r "%INSTALL_DIR%\requirements.txt" --quiet
) else (
    pip install streamlit pandas numpy plotly scipy scikit-learn sqlalchemy pyserial xlsxwriter openpyxl psycopg2-binary --quiet
)

if %errorLevel% neq 0 (
    echo ERROR: Failed to install dependencies.
    pause
    exit /b 1
)
echo   Dependencies installed successfully.

REM ---- Create Streamlit config ----
echo.
echo [4/5] Configuring application...
if not exist "%INSTALL_DIR%\.streamlit" mkdir "%INSTALL_DIR%\.streamlit"

if not exist "%INSTALL_DIR%\.streamlit\config.toml" (
    (
        echo [server]
        echo headless = true
        echo address = "127.0.0.1"
        echo port = 5000
        echo.
        echo [theme]
        echo base = "light"
    ) > "%INSTALL_DIR%\.streamlit\config.toml"
)
echo   Application configured.

REM ---- Create desktop shortcut ----
echo.
echo [5/5] Creating shortcuts...

set "SHORTCUT_PATH=%USERPROFILE%\Desktop\AFBR-S20W2VI Control.lnk"
set "LAUNCHER=%INSTALL_DIR%\installer\launch_app.bat"

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
    "$ws = New-Object -ComObject WScript.Shell; ^
     $s = $ws.CreateShortcut('%SHORTCUT_PATH%'); ^
     $s.TargetPath = '%LAUNCHER%'; ^
     $s.WorkingDirectory = '%INSTALL_DIR%'; ^
     $s.Description = 'AFBR-S20W2VI Control Application'; ^
     $s.IconLocation = 'shell32.dll,22'; ^
     $s.Save()" >nul 2>&1

if %errorLevel% equ 0 (
    echo   Desktop shortcut created.
) else (
    echo   Note: Could not create desktop shortcut automatically.
    echo   You can launch the app by running: %LAUNCHER%
)

REM ---- Create Start Menu shortcut ----
set "START_MENU=%APPDATA%\Microsoft\Windows\Start Menu\Programs\AFBR-S20W2VI Control"
if not exist "%START_MENU%" mkdir "%START_MENU%"

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
    "$ws = New-Object -ComObject WScript.Shell; ^
     $s = $ws.CreateShortcut('%START_MENU%\AFBR-S20W2VI Control Application.lnk'); ^
     $s.TargetPath = '%LAUNCHER%'; ^
     $s.WorkingDirectory = '%INSTALL_DIR%'; ^
     $s.Description = 'AFBR-S20W2VI Control Application'; ^
     $s.IconLocation = 'shell32.dll,22'; ^
     $s.Save()" >nul 2>&1

echo.
echo ============================================================
echo   Installation Complete!
echo ============================================================
echo.
echo   The application has been installed successfully.
echo.
echo   To launch: Double-click the desktop shortcut
echo              or run: %LAUNCHER%
echo.
echo   The app will open in your default web browser at:
echo   http://localhost:5000
echo.
set /p LAUNCH_NOW="Launch the application now? (Y/N): "
if /i "%LAUNCH_NOW%"=="Y" (
    start "" "%LAUNCHER%"
)

endlocal
