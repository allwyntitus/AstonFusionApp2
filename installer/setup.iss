; ============================================================
; AFBR-S20W2VI Control Application - Inno Setup Script
; Compile with Inno Setup 6.x: https://jrsoftware.org/isinfo.php
; ============================================================

#define AppName "AFBR-S20W2VI Control Application"
#define AppVersion "1.0"
#define AppPublisher "Broadcom Inc."
#define AppURL "https://www.broadcom.com"
#define AppExeName "launch_app.bat"
#define MinPythonVersion "3.11"

[Setup]
AppId={{A7F3B2C1-D4E5-4F6A-8B9C-0D1E2F3A4B5C}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
AppPublisherURL={#AppURL}
AppSupportURL={#AppURL}
AppUpdatesURL={#AppURL}
DefaultDirName={autopf}\AFBR-S20W2VI Control
DefaultGroupName={#AppName}
AllowNoIcons=yes
; Require admin for Program Files installation
PrivilegesRequired=admin
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=dist
OutputBaseFilename=AFBR-S20W2VI_Control_Setup_v{#AppVersion}
SetupIconFile=
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
WizardResizable=yes
DisableProgramGroupPage=no
; Show license if present
; LicenseFile=license.txt
; Show readme after install
; InfoAfterFile=readme.txt
UninstallDisplayName={#AppName}
UninstallDisplayIcon={app}\installer\launch_app.bat
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "quicklaunchicon"; Description: "{cm:CreateQuickLaunchIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked; OnlyBelowVersion: 6.1

[Files]
; Application source files
Source: "..\app.py";                DestDir: "{app}"; Flags: ignoreversion
Source: "..\advanced_analytics.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\config_manager.py";     DestDir: "{app}"; Flags: ignoreversion
Source: "..\data_processor.py";     DestDir: "{app}"; Flags: ignoreversion
Source: "..\database_manager.py";   DestDir: "{app}"; Flags: ignoreversion
Source: "..\device_manager.py";     DestDir: "{app}"; Flags: ignoreversion
Source: "..\device_config.json";    DestDir: "{app}"; Flags: ignoreversion
Source: "..\requirements.txt";      DestDir: "{app}"; Flags: ignoreversion

; Pages
Source: "..\pages\*";               DestDir: "{app}\pages"; Flags: ignoreversion recursesubdirs

; Streamlit config
Source: "..\.streamlit\config.toml"; DestDir: "{app}\.streamlit"; Flags: ignoreversion

; Installer scripts
Source: "launch_app.bat";           DestDir: "{app}\installer"; Flags: ignoreversion
Source: "install.bat";              DestDir: "{app}\installer"; Flags: ignoreversion
Source: "setup_venv.bat";           DestDir: "{app}\installer"; Flags: ignoreversion

[Icons]
; Start Menu shortcut
Name: "{group}\{#AppName}";          Filename: "{app}\installer\launch_app.bat"; WorkingDir: "{app}"; Comment: "Launch AFBR-S20W2VI Control Application"
Name: "{group}\Uninstall {#AppName}"; Filename: "{uninstallexe}"

; Desktop shortcut (optional)
Name: "{autodesktop}\{#AppName}";   Filename: "{app}\installer\launch_app.bat"; WorkingDir: "{app}"; Comment: "Launch AFBR-S20W2VI Control Application"; Tasks: desktopicon

; Quick launch shortcut (Windows XP/Vista)
Name: "{userappdata}\Microsoft\Internet Explorer\Quick Launch\{#AppName}"; Filename: "{app}\installer\launch_app.bat"; Tasks: quicklaunchicon

[Run]
; Set up virtual environment and install packages after files are copied
Filename: "{app}\installer\setup_venv.bat"; Parameters: "{app}"; WorkingDir: "{app}"; \
    StatusMsg: "Installing Python dependencies (this may take several minutes)..."; \
    Flags: waituntilterminated runhidden

; Optionally launch the app after install
Filename: "{app}\installer\launch_app.bat"; Description: "{cm:LaunchProgram,{#StringChange(AppName, '&', '&&')}}"; \
    WorkingDir: "{app}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; Remove the virtual environment on uninstall
Type: filesandordirs; Name: "{app}\.venv"
Type: filesandordirs; Name: "{app}\__pycache__"
Type: filesandordirs; Name: "{app}\pages\__pycache__"

[Code]
// ---------- Helper functions ----------

function PythonInstalled: Boolean;
var
  ResultCode: Integer;
begin
  Result := Exec('python', '--version', '', SW_HIDE, ewWaitUntilTerminated, ResultCode) and (ResultCode = 0);
  if not Result then
    Result := Exec('python3', '--version', '', SW_HIDE, ewWaitUntilTerminated, ResultCode) and (ResultCode = 0);
end;

function GetPythonVersion: String;
var
  ResultCode: Integer;
  TempFile: String;
  Lines: TArrayOfString;
begin
  Result := '';
  TempFile := ExpandConstant('{tmp}\pyver.txt');
  if Exec('cmd', '/c python --version > "' + TempFile + '" 2>&1', '', SW_HIDE, ewWaitUntilTerminated, ResultCode) then begin
    if LoadStringsFromFile(TempFile, Lines) and (GetArrayLength(Lines) > 0) then
      Result := Lines[0];
  end;
end;

function IsPythonVersionOk: Boolean;
var
  ResultCode: Integer;
begin
  // Run python inline version check
  Result := Exec('python', '-c "import sys; exit(0 if sys.version_info >= (3,11) else 1)"',
                 '', SW_HIDE, ewWaitUntilTerminated, ResultCode) and (ResultCode = 0);
end;

// ---------- InitializeSetup ----------

function InitializeSetup(): Boolean;
var
  Answer: Integer;
begin
  Result := True;

  // Check if Python is installed
  if not PythonInstalled then begin
    Answer := MsgBox(
      'Python 3.11 or later is required but was not found on this system.' + #13#10 + #13#10 +
      'Please install Python from https://www.python.org/downloads/' + #13#10 +
      'Make sure to check "Add Python to PATH" during installation.' + #13#10 + #13#10 +
      'Would you like to open the Python download page now?',
      mbConfirmation, MB_YESNO);

    if Answer = IDYES then
      ShellExec('open', 'https://www.python.org/downloads/', '', '', SW_SHOW, ewNoWait, Answer);

    Result := False;
    Exit;
  end;

  // Check Python version
  if not IsPythonVersionOk then begin
    MsgBox(
      'Python 3.11 or later is required.' + #13#10 +
      'Your current Python version is too old.' + #13#10 + #13#10 +
      'Please install Python 3.11 or later from https://www.python.org/downloads/',
      mbError, MB_OK);
    Result := False;
    Exit;
  end;
end;

// ---------- CurStepChanged ----------

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then begin
    // Nothing extra needed; setup_venv.bat handles venv creation
  end;
end;
