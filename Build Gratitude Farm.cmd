@echo off
cd /d "%~dp0"
node tools\gratitude-farm\build-local.mjs
if errorlevel 1 (
 echo.
 echo Build stopped. Read the message above. Existing mockups and Casey files are retained.
)
echo.
pause
