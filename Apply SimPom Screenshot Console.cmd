@echo off
cd /d "%~dp0"
node tools\simpom\install-screenshot-console.mjs
if errorlevel 1 (
 echo.
 echo Update stopped. Your existing app code is kept. Read the message above.
)
echo.
pause
