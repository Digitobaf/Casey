@echo off
cd /d "%~dp0"
node tools\simpom\install-music.mjs
if errorlevel 1 (
 echo.
 echo Music setup stopped. Read the message above. Your existing code is kept.
)
echo.
pause
