@echo off
cd /d "%~dp0"
node tools\corkboard\fix-tray-scrollbar.mjs
if errorlevel 1 (
 echo.
 echo Fix stopped. Read the message above and Cork Board Tray Fix Result.txt.
)
echo.
pause
