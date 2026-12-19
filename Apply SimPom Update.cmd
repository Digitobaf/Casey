@echo off
cd /d "%~dp0"
node tools\simpom\install-update.mjs
if errorlevel 1 (
 echo.
 echo Setup stopped. Read the message above. Your existing app code is kept.
)
echo.
pause
