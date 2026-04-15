============================================================
  AFBR-S20W2VI Control Application - Windows Installer Guide
============================================================

This folder contains everything needed to install the application
on Windows. There are two installation methods available:


------------------------------------------------------------
METHOD 1: Compiled Installer (.exe)  [RECOMMENDED]
------------------------------------------------------------
This method creates a professional Windows installer (.exe) using
Inno Setup 6. The resulting installer handles everything automatically,
including Python checks, virtual environment setup, and shortcuts.

STEPS:
  1. Install Inno Setup 6 (free):
     https://jrsoftware.org/isinfo.php

  2. Open Inno Setup Compiler.

  3. Open the file: installer\setup.iss
     (File > Open)

  4. Click Build > Compile  (or press F9).

  5. The compiled installer is saved to:
     installer\dist\AFBR-S20W2VI_Control_Setup_v1.0.exe

  6. Distribute that single .exe file. When run, it will:
     - Verify Python 3.11+ is installed (prompts to download if not)
     - Copy all application files to Program Files
     - Create a Python virtual environment
     - Install all dependencies automatically
     - Add Start Menu and (optionally) Desktop shortcuts
     - Provide an Uninstall entry in Windows Settings


------------------------------------------------------------
METHOD 2: Batch Script Installer  [NO BUILD TOOLS REQUIRED]
------------------------------------------------------------
If you do not want to compile an .exe, copy the entire project
folder to the target Windows machine and run:

  installer\install.bat  (right-click > Run as Administrator)

This script will:
  - Check for Python 3.11+ and attempt to install it via winget
    if it is not found
  - Create a Python virtual environment inside the project folder
  - Install all dependencies from requirements.txt
  - Create a Desktop shortcut and Start Menu entry
  - Offer to launch the application immediately


------------------------------------------------------------
LAUNCHING THE APPLICATION (after install)
------------------------------------------------------------
Use any of these methods to start the app:

  - Double-click the Desktop shortcut "AFBR-S20W2VI Control"
  - Open the Start Menu and find "AFBR-S20W2VI Control Application"
  - Run: installer\launch_app.bat  from the installation folder

The application opens in your default web browser at:
  http://localhost:5000

The browser window can be closed and re-opened at any time while
the launcher window remains open. Close the launcher window to
stop the application server.


------------------------------------------------------------
REQUIREMENTS
------------------------------------------------------------
  - Windows 10 (64-bit) or Windows 11
  - Python 3.11 or later  (https://www.python.org/downloads/)
    > During Python installation, check "Add Python to PATH"
  - Internet connection (for initial dependency download)
  - ~500 MB disk space


------------------------------------------------------------
UNINSTALLING
------------------------------------------------------------
Method 1 (.exe installer):
  Open Windows Settings > Apps > Installed apps
  Find "AFBR-S20W2VI Control Application" and click Uninstall.

Method 2 (batch script):
  Delete the project folder and the Desktop/Start Menu shortcuts.


------------------------------------------------------------
TROUBLESHOOTING
------------------------------------------------------------
Q: The app does not open in my browser.
A: Open your browser manually and go to http://localhost:5000

Q: "Python not found" error during install.bat
A: Install Python from https://www.python.org/downloads/
   Make sure to check "Add Python to PATH" during setup.
   Then run install.bat again.

Q: Port 5000 is already in use.
A: Edit .streamlit\config.toml and change the port number,
   then edit installer\launch_app.bat to match.

Q: Dependency installation fails.
A: Ensure you have an internet connection and run:
   .venv\Scripts\pip.exe install -r requirements.txt

============================================================
