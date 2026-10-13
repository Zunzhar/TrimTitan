[Setup]
AppId={{A9D2F6B1-71C4-4C67-9E83-28F3A6C01245}
AppName=TrimTitan
AppVersion=0.1.0
AppPublisher=Zunzhar
DefaultDirName={localappdata}\Programs\TrimTitan
DefaultGroupName=TrimTitan
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64
OutputDir=dist\installer
OutputBaseFilename=TrimTitan-Setup-0.1.0
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\TrimTitanGUI.exe

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Files]
Source: "package\TrimTitan\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\TrimTitan"; Filename: "{app}\TrimTitanGUI.exe"
Name: "{autodesktop}\TrimTitan"; Filename: "{app}\TrimTitanGUI.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\TrimTitanGUI.exe"; Description: "Launch TrimTitan"; Flags: postinstall skipifsilent
