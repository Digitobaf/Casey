@echo off
cd /d "%~dp0"
node tools\corkboard\fix-notes.mjs
if errorlevel 1 (
 echo.
 echo Fix stopped. Read the message above; your previous file is preserved.
)
echo.
pause
