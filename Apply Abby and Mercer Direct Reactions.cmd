@echo off
cd /d "%~dp0"
node tools\aim-direct-reactions.mjs
if errorlevel 1 (
 echo.
 echo Update stopped. Read the message above. Keep your existing files.
)
echo.
pause
