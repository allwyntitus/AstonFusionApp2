@echo off
REM This script is called by the Inno Setup installer after files are copied.
REM It creates the virtual environment and installs all dependencies.
setlocal

set "APP_DIR=%~1"
if "%APP_DIR%"=="" set "APP_DIR=%~dp0.."

cd /d "%APP_DIR%"

echo Creating Python virtual environment...
python -m venv "%APP_DIR%\.venv"
if %errorLevel% neq 0 (
    echo FAILED to create virtual environment.
    exit /b 1
)

echo Upgrading pip...
"%APP_DIR%\.venv\Scripts\python.exe" -m pip install --upgrade pip --quiet

echo Installing application dependencies...
if exist "%APP_DIR%\requirements.txt" (
    "%APP_DIR%\.venv\Scripts\pip.exe" install -r "%APP_DIR%\requirements.txt" --quiet
) else (
    "%APP_DIR%\.venv\Scripts\pip.exe" install streamlit pandas numpy plotly scipy scikit-learn sqlalchemy pyserial xlsxwriter openpyxl psycopg2-binary --quiet
)

if %errorLevel% neq 0 (
    echo FAILED to install dependencies.
    exit /b 1
)

echo Dependencies installed successfully.
endlocal
exit /b 0
