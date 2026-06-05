param(
    [string]$Configuration = "Release",
    [string]$Version = "0.1.1"
)

$ErrorActionPreference = "Stop"

$RepoRoot = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$StageRoot = Join-Path $RepoRoot "dist\windows\BizSuite"
$InstallerOut = Join-Path $RepoRoot "dist\windows\installer"
$RuntimeSource = Join-Path $RepoRoot ".pixi\envs\default"
$WinSwSource = Join-Path $PSScriptRoot "vendor\WinSW-x64.exe"
$TrayProject = Join-Path $PSScriptRoot "tray\BizSuite.Tray.csproj"
$InnoScript = Join-Path $PSScriptRoot "installer\BizSuite.iss"
$DotnetExe = "dotnet"
$IsccExe = "iscc"

function Require-Command($Name) {
    if (-not (Get-Command $Name -ErrorAction SilentlyContinue)) {
        throw "Missing required command: $Name"
    }
}

function New-CleanDirectory($Path) {
    if (Test-Path $Path) {
        Remove-Item -LiteralPath $Path -Recurse -Force
    }
    New-Item -ItemType Directory -Force -Path $Path | Out-Null
}

function Assert-LastExitCode($Step) {
    if ($LASTEXITCODE -ne 0) {
        throw "$Step failed with exit code $LASTEXITCODE"
    }
}

Require-Command pixi

$UserDotnet = Join-Path $env:USERPROFILE ".dotnet\dotnet.exe"
if (Test-Path $UserDotnet) {
    $DotnetExe = $UserDotnet
} else {
    Require-Command dotnet
}

$InnoSetupX86 = "C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
$InnoSetupX64 = "C:\Program Files\Inno Setup 6\ISCC.exe"
if (Test-Path $InnoSetupX86) {
    $IsccExe = $InnoSetupX86
} elseif (Test-Path $InnoSetupX64) {
    $IsccExe = $InnoSetupX64
} else {
    Require-Command iscc
}

if (-not (Test-Path $RuntimeSource)) {
    throw "Runtime not found: $RuntimeSource. Run pixi install first."
}

if (-not (Test-Path $WinSwSource)) {
    throw "WinSW wrapper not found: $WinSwSource"
}

Set-Location $RepoRoot

pixi run frontend-build
Assert-LastExitCode "frontend build"
pixi run python backend/manage.py collectstatic --noinput
Assert-LastExitCode "collectstatic"

New-CleanDirectory $StageRoot
New-Item -ItemType Directory -Force -Path $InstallerOut | Out-Null

Copy-Item -Path (Join-Path $RepoRoot "backend") -Destination (Join-Path $StageRoot "backend") -Recurse
Copy-Item -Path (Join-Path $RepoRoot "frontend\dist") -Destination (Join-Path $StageRoot "frontend\dist") -Recurse
Copy-Item -Path (Join-Path $RepoRoot "staticfiles") -Destination (Join-Path $StageRoot "staticfiles") -Recurse
Copy-Item -Path $RuntimeSource -Destination (Join-Path $StageRoot "runtime") -Recurse

New-Item -ItemType Directory -Force -Path (Join-Path $StageRoot "service") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $StageRoot "tray") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $StageRoot "scripts") | Out-Null

Copy-Item -Path (Join-Path $PSScriptRoot "service\run-service.cmd") -Destination (Join-Path $StageRoot "service\run-service.cmd")
Copy-Item -Path (Join-Path $PSScriptRoot "service\BizSuiteService.xml") -Destination (Join-Path $StageRoot "service\BizSuiteService.xml")
Copy-Item -Path $WinSwSource -Destination (Join-Path $StageRoot "service\BizSuiteService.exe")
Copy-Item -Path (Join-Path $PSScriptRoot "scripts\postinstall.ps1") -Destination (Join-Path $StageRoot "scripts\postinstall.ps1")
Copy-Item -Path (Join-Path $PSScriptRoot "scripts\backup-now.cmd") -Destination (Join-Path $StageRoot "scripts\backup-now.cmd")
Copy-Item -Path (Join-Path $PSScriptRoot "scripts\uninstall.ps1") -Destination (Join-Path $StageRoot "scripts\uninstall.ps1")

$TrayPublish = Join-Path $RepoRoot "dist\windows\tray-publish"
New-CleanDirectory $TrayPublish
& $DotnetExe publish $TrayProject -c $Configuration -r win-x64 --self-contained true `
    /p:PublishSingleFile=true /p:Version=$Version /p:DebugType=None `
    -o $TrayPublish
Assert-LastExitCode "tray publish"
Copy-Item -Path (Join-Path $TrayPublish "BizSuite.Tray.exe") -Destination (Join-Path $StageRoot "tray\BizSuiteTray.exe")

& $IsccExe "/DBizSuiteVersion=$Version" "/O$InstallerOut" $InnoScript
Assert-LastExitCode "installer compile"

Write-Host "Installer created in $InstallerOut"
