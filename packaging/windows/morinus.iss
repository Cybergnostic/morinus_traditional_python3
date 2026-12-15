; Inno Setup script for the Windows installers; build.ps1 runs it after
; PyInstaller. Installs per user into a writable folder, because Morinus
; keeps its settings (Opts), charts (Hors) and places (Res) beside the exe.
;
; It makes three kinds of installer:
;   the whole program       (default)
;   an update               /DPatchFrom=1.5.0: only the files changed since that version
;   Morinus Classic         /DClassic: the 2014 program (branch clean-port)
;
; The program runs the first two itself to update (updates.py), with /SILENT
; /UPDATE=1 and, for a copy unpacked from the .zip, /PORTABLE=1.

#ifndef AppVersion
  #define AppVersion "dev"
#endif
#ifdef Classic
  #define AppName "Morinus Classic"
  #define AppGuid "{{B0D6C9E4-52A7-4C1B-8E35-1F7A94D2C603}"
  #define BaseName "MorinusClassic"
  #define ExeName "MorinusClassic.exe"
#else
  #define AppName "Morinus Traditional"
  #define AppGuid "{{6F4B7E2A-3C1D-4E8F-9A2B-7D5C1E3F8A90}"
  #define BaseName "MorinusTraditional"
  #define ExeName "Morinus.exe"
#endif
#ifndef SourceDir
  #define SourceDir "..\..\dist\Morinus"
#endif

[Setup]
AppId={#AppGuid}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=Cybergnostic
AppPublisherURL=https://github.com/Cybergnostic/morinus_traditional_python3
DefaultDirName={localappdata}\Programs\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
LicenseFile=..\..\LICENSE
SetupIconFile=..\..\build\morinus.ico
UninstallDisplayIcon={app}\{#ExeName}
OutputDir=..\..\dist
#ifdef PatchFrom
OutputBaseFilename={#BaseName}-{#AppVersion}-update-from-{#PatchFrom}
#else
OutputBaseFilename={#BaseName}-{#AppVersion}-setup
#endif
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
; a copy unpacked from the .zip gets no uninstaller when it updates itself
Uninstallable=not IsPortable
CreateUninstallRegKey=not IsPortable

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked; Check: not IsUpdate

#ifdef PatchFrom
  #include "..\..\build\patch\deleted.iss"
#endif

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Dirs]
; settings and charts are the user's: kept on uninstall
Name: "{app}\Opts"; Flags: uninsneveruninstall
Name: "{app}\Hors"; Flags: uninsneveruninstall

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#ExeName}"; WorkingDir: "{app}"; Check: not IsPortable
Name: "{group}\Uninstall {#AppName}"; Filename: "{uninstallexe}"; Check: not IsPortable
Name: "{userdesktop}\{#AppName}"; Filename: "{app}\{#ExeName}"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#ExeName}"; WorkingDir: "{app}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent
Filename: "{app}\{#ExeName}"; WorkingDir: "{app}"; Flags: nowait; Check: IsUpdate

[Code]
function IsPortable: Boolean;
begin
  Result := ExpandConstant('{param:PORTABLE|0}') = '1';
end;

function IsUpdate: Boolean;
begin
  Result := ExpandConstant('{param:UPDATE|0}') = '1';
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  Tries: Integer;
  Exe: TFileStream;
#ifdef PatchFrom
  Installed: AnsiString;
#endif
begin
  Result := '';
#ifdef PatchFrom
  { only the changed files are here: over another version they would not fit }
  if not LoadStringFromFile(ExpandConstant('{app}\version.txt'), Installed) then
    Installed := '';
  if Trim(String(Installed)) <> '{#PatchFrom}' then
  begin
    Result := 'This update is for {#AppName} {#PatchFrom}. Please download the whole program instead.';
    Exit;
  end;
#endif
  { the program has just closed: wait until Windows lets go of its file }
  if IsUpdate then
  begin
    for Tries := 1 to 40 do
    begin
      if not FileExists(ExpandConstant('{app}\{#ExeName}')) then
        Break;
      try
        Exe := TFileStream.Create(ExpandConstant('{app}\{#ExeName}'), fmOpenReadWrite or fmShareExclusive);
        Exe.Free;
        Break;
      except
        Sleep(250);
      end;
    end;
  end;
end;
