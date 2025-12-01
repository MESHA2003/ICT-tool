; Bumbuli ICT Tools Inventory System Installer Script
; Created for PyInstaller-built app by Meshack Ezra Mandia

[Setup]
AppName=Bumbuli ICT Tools Inventory System
AppVersion=1.0
AppPublisher=Bumbuli District Council
AppPublisherURL=https://bumbuli.go.tz
DefaultDirName={pf}\Bumbuli ICT Tools System
DefaultGroupName=Bumbuli ICT Tools System
UninstallDisplayIcon={app}\main.exe
OutputDir=Output
OutputBaseFilename=BumbuliSetup
SetupIconFile=Bumbuli.ico
Compression=lzma
SolidCompression=yes
WizardStyle=modern
DisableProgramGroupPage=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; GroupDescription: "Additional icons:"; Flags: unchecked

[Files]
Source: "dist\main.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "Bumbuli.png"; DestDir: "{app}"; Flags: ignoreversion
Source: "db.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "Bumbuli.ico"; DestDir: "{app}"; Flags: ignoreversion
; NOTE: Don't use "Flags: ignoreversion" on shared system files

[Icons]
Name: "{group}\Bumbuli ICT Tools System"; Filename: "{app}\main.exe"; IconFilename: "{app}\Bumbuli.ico"
Name: "{commondesktop}\Bumbuli ICT Tools System"; Filename: "{app}\main.exe"; Tasks: desktopicon; IconFilename: "{app}\Bumbuli.ico"

[Run]
Filename: "{app}\main.exe"; Description: "Launch Bumbuli ICT Tools System"; Flags: nowait postinstall skipifsilent
