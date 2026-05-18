@echo off
setlocal

set "APP_DIR=%~dp0.."
set "PYTHON=%APP_DIR%\runtime\python.exe"
set "BIZSUITE_ENV_FILE=%ProgramData%\BizSuite\config\app.env"
if exist "%BIZSUITE_ENV_FILE%" (
  for /f "usebackq tokens=1,* delims==" %%A in ("%BIZSUITE_ENV_FILE%") do (
    if /I "%%A"=="BIZSUITE_BIND" set "BIZSUITE_BIND=%%B"
    if /I "%%A"=="BIZSUITE_PORT" set "BIZSUITE_PORT=%%B"
  )
)
if "%BIZSUITE_BIND%"=="" set "BIZSUITE_BIND=127.0.0.1"
if "%BIZSUITE_PORT%"=="" set "BIZSUITE_PORT=8000"

cd /d "%APP_DIR%\backend"
"%PYTHON%" -m waitress --listen=%BIZSUITE_BIND%:%BIZSUITE_PORT% config.wsgi:application
