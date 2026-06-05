param(
    [string]$InstallDir,
    [string]$BindHost = "127.0.0.1",
    [int]$Port = 8000,
    [string]$Version = "0.1.0"
)

$ErrorActionPreference = "Stop"

$ProgramDataDir = Join-Path $env:ProgramData "BizSuite"
$ConfigDir = Join-Path $ProgramDataDir "config"
$DataDir = Join-Path $ProgramDataDir "data"
$MediaDir = Join-Path $ProgramDataDir "media"
$BackupDir = Join-Path $ProgramDataDir "backups"
$LogDir = Join-Path $ProgramDataDir "logs"
$ImportDir = Join-Path $ProgramDataDir "imports"

foreach ($dir in @($ConfigDir, $DataDir, $MediaDir, $BackupDir, $LogDir, $ImportDir)) {
    New-Item -ItemType Directory -Force -Path $dir | Out-Null
}

$AppEnv = Join-Path $ConfigDir "app.env"
$DbPath = Join-Path $DataDir "app.sqlite3"

if (-not (Test-Path $AppEnv)) {
    $envContent = @(
        "DJANGO_DEBUG=0",
        "DJANGO_SECRET_KEY=$([guid]::NewGuid().ToString('N'))",
        "DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost",
        "BIZSUITE_DATA_DIR=$DataDir",
        "BIZSUITE_MEDIA_DIR=$MediaDir",
        "BIZSUITE_BACKUP_DIR=$BackupDir",
        "BIZSUITE_DB_PATH=$DbPath",
        "BIZSUITE_APP_VERSION=$Version",
        "BIZSUITE_BIND=$BindHost",
        "BIZSUITE_PORT=$Port"
    )
    if ($BindHost -eq "0.0.0.0") {
        $envContent[2] = "DJANGO_ALLOWED_HOSTS=*"
    }
    Set-Content -LiteralPath $AppEnv -Value $envContent -Encoding UTF8
} else {
    $lines = Get-Content -LiteralPath $AppEnv
    $lines = $lines -replace '^BIZSUITE_APP_VERSION=.*', "BIZSUITE_APP_VERSION=$Version"
    Set-Content -LiteralPath $AppEnv -Value $lines -Encoding UTF8
    foreach ($line in $lines) {
        if ($line -match '^BIZSUITE_BIND=(.+)$')  { $BindHost = $Matches[1] }
        if ($line -match '^BIZSUITE_PORT=(\d+)$') { $Port = [int]$Matches[1] }
    }
}

[Environment]::SetEnvironmentVariable("BIZSUITE_ENV_FILE", $AppEnv, "Machine")
[Environment]::SetEnvironmentVariable("BIZSUITE_BIND", $BindHost, "Machine")
[Environment]::SetEnvironmentVariable("BIZSUITE_PORT", "$Port", "Machine")

New-Item -Path "HKLM:\Software\BizSuite" -Force | Out-Null
Set-ItemProperty -Path "HKLM:\Software\BizSuite" -Name "InstallDir" -Value $InstallDir
Set-ItemProperty -Path "HKLM:\Software\BizSuite" -Name "DataDir" -Value $ProgramDataDir
Set-ItemProperty -Path "HKLM:\Software\BizSuite" -Name "BindHost" -Value $BindHost
Set-ItemProperty -Path "HKLM:\Software\BizSuite" -Name "Port" -Value $Port
Set-ItemProperty -Path "HKLM:\Software\BizSuite" -Name "Version" -Value $Version

$env:BIZSUITE_ENV_FILE = $AppEnv
$env:BIZSUITE_BIND = $BindHost
$env:BIZSUITE_PORT = "$Port"

$Python = Join-Path $InstallDir "runtime\python.exe"
Push-Location $InstallDir
& $Python "backend\manage.py" migrate --noinput
& $Python "backend\manage.py" collectstatic --noinput
Pop-Location
