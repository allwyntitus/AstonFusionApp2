@echo off
title AFBR-S20W2VI Control Application
cd /d "%~dp0"

echo Starting AFBR-S20W2VI Control Application...

REM Check if virtual environment exists
if not exist ".venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found.
    echo Please run install.bat first.
    pause
    exit /b 1
)

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Start Streamlit in background
echo Launching application on http://localhost:5000
start /B python -m streamlit run app.py --server.port 5000 --server.headless true --server.address 127.0.0.1

REM Wait briefly for server to start
timeout /t 3 /nobreak >nul

REM Open browser
start http://localhost:5000

echo Application is running. Close this window to stop the server.
echo.
echo Press Ctrl+C or close this window to stop the application.
echo.

REM Keep window open so the server stays alive
python -m streamlit run app.py --server.port 5000 --server.headless true --server.address 127.0.0.1
