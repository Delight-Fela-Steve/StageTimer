; Inno Setup script for the Windows installer.
; Build the app with PyInstaller first, then from the repository root:
;   iscc /DAppVersion=1.2.3 /DFileVersion=1.2.3 packaging\windows\installer.iss
; Optional: /DAppIcon=<absolute path to icon.ico>
; Output: dist\StageCountdown-<AppVersion>-windows-x64-setup.exe

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif
#ifndef FileVersion
  #define FileVersion "0.0.0"
#endif
#define AppName "Stage Countdown"
#define AppExe "Stage Countdown.exe"

[Setup]
; Keep AppId fixed: it is how new versions find and upgrade the installed one.
AppId={{59603896-4D97-4743-BC90-D61D05F6C520}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisherURL=https://github.com/Delight-Fela-Steve/StageTimer
AppSupportURL=https://github.com/Delight-Fela-Steve/StageTimer/issues
AppUpdatesURL=https://github.com/Delight-Fela-Steve/StageTimer/releases
VersionInfoVersion={#FileVersion}
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
; Installs for the current user without admin rights; the dialog offers "all users".
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\..\dist
OutputBaseFilename=StageCountdown-{#AppVersion}-windows-x64-setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\{#AppExe}
UninstallDisplayName={#AppName}
CloseApplications=yes
#ifdef AppIcon
SetupIconFile={#AppIcon}
#endif

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[InstallDelete]
; Remove the previous version's bundled libraries so upgrades leave no stale files.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "..\..\dist\{#AppName}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent
