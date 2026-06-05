#define AppName "BizSuite"
#ifndef BizSuiteVersion
#define BizSuiteVersion "0.1.0"
#endif

[Setup]
AppId={{D00F7A29-F8F6-4F51-AB6A-7C2D5AB4B5E2}
AppName={#AppName}
AppVersion={#BizSuiteVersion}
AppPublisher=BizSuite
DefaultDirName={autopf}\BizSuite
DefaultGroupName=BizSuite
DisableProgramGroupPage=yes
PrivilegesRequired=admin
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64
OutputBaseFilename=BizSuite-Setup-x64
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\tray\BizSuiteTray.exe
CloseApplications=yes

[Tasks]
Name: "lanaccess"; Description: "允许局域网访问 8000 端口"; Flags: unchecked

[Files]
Source: "..\..\..\dist\windows\BizSuite\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{commondesktop}\BizSuite"; Filename: "{app}\tray\BizSuiteTray.exe"; WorkingDir: "{app}"
Name: "{group}\BizSuite"; Filename: "{app}\tray\BizSuiteTray.exe"; WorkingDir: "{app}"
Name: "{group}\打开业务系统"; Filename: "http://127.0.0.1:8000/"
Name: "{group}\卸载 BizSuite"; Filename: "{uninstallexe}"

[Registry]
Root: HKLM; Subkey: "Software\BizSuite"; ValueType: string; ValueName: "InstallDir"; ValueData: "{app}"; Flags: uninsdeletekey
Root: HKLM; Subkey: "Software\BizSuite"; ValueType: string; ValueName: "DataDir"; ValueData: "{commonappdata}\BizSuite"; Flags: uninsdeletekey
Root: HKLM; Subkey: "Software\BizSuite"; ValueType: string; ValueName: "Version"; ValueData: "{#BizSuiteVersion}"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "BizSuiteTray"; ValueData: """{app}\tray\BizSuiteTray.exe"""; Flags: uninsdeletevalue

[Run]
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\scripts\postinstall.ps1"" -InstallDir ""{app}"" -BindHost ""127.0.0.1"" -Port 8000 -Version ""{#BizSuiteVersion}"""; Flags: runhidden waituntilterminated; Check: NotLanAccessSelected
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\scripts\postinstall.ps1"" -InstallDir ""{app}"" -BindHost ""0.0.0.0"" -Port 8000 -Version ""{#BizSuiteVersion}"""; Flags: runhidden waituntilterminated; Check: LanAccessSelected
Filename: "{app}\service\BizSuiteService.exe"; Parameters: "install"; Flags: runhidden waituntilterminated
Filename: "{app}\service\BizSuiteService.exe"; Parameters: "start"; Flags: runhidden waituntilterminated
Filename: "netsh.exe"; Parameters: "advfirewall firewall add rule name=""BizSuite 8000"" dir=in action=allow protocol=TCP localport=8000"; Flags: runhidden waituntilterminated; Check: LanAccessSelected
Filename: "{app}\tray\BizSuiteTray.exe"; Description: "启动 BizSuite"; Flags: nowait postinstall skipifsilent

[UninstallRun]
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\scripts\uninstall.ps1"""; Flags: runhidden waituntilterminated

[UninstallDelete]
Type: filesandordirs; Name: "{app}"
Type: filesandordirs; Name: "{commonappdata}\BizSuite"; Check: DeleteDataSelected

[Code]
var
  DeleteData: Boolean;

function LanAccessSelected: Boolean;
begin
  Result := WizardIsTaskSelected('lanaccess');
end;

function NotLanAccessSelected: Boolean;
begin
  Result := not WizardIsTaskSelected('lanaccess');
end;

function InitializeUninstall: Boolean;
begin
  Result := True;
  DeleteData := False;

  if MsgBox(
    '是否同时删除 BizSuite 的业务数据、备份、日志和配置？' + #13#10#13#10 +
    '默认建议选择“否”，这样重新安装后仍可继续使用原数据。',
    mbConfirmation,
    MB_YESNO
  ) = IDYES then
  begin
    DeleteData := MsgBox(
      '请再次确认：此操作会永久删除 C:\ProgramData\BizSuite 下的数据和备份。',
      mbError,
      MB_YESNO
    ) = IDYES;
  end;
end;

function DeleteDataSelected: Boolean;
begin
  Result := DeleteData;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  ServiceExe: String;
  ResultCode: Integer;
begin
  if CurStep = ssInstall then
  begin
    ServiceExe := ExpandConstant('{app}\service\BizSuiteService.exe');
    if FileExists(ServiceExe) then
    begin
      Exec(ServiceExe, 'stop',      '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
      Exec(ServiceExe, 'uninstall', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
    end;
  end;
end;
