@echo off
setlocal

set "APP_DIR=%~dp0.."
set "PYTHON=%APP_DIR%\runtime\python.exe"
set "BIZSUITE_ENV_FILE=%ProgramData%\BizSuite\config\app.env"

cd /d "%APP_DIR%"
"%PYTHON%" backend\manage.py backup_database
