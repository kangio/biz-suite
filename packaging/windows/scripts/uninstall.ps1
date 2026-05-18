$ErrorActionPreference = "Continue"

taskkill.exe /IM BizSuiteTray.exe /F 2>$null

$serviceExe = Join-Path $PSScriptRoot "..\service\BizSuiteService.exe"
if (Test-Path $serviceExe) {
    & $serviceExe stop
    & $serviceExe uninstall
}

netsh.exe advfirewall firewall delete rule name="BizSuite 8000"

[Environment]::SetEnvironmentVariable("BIZSUITE_ENV_FILE", $null, "Machine")
[Environment]::SetEnvironmentVariable("BIZSUITE_BIND", $null, "Machine")
[Environment]::SetEnvironmentVariable("BIZSUITE_PORT", $null, "Machine")
