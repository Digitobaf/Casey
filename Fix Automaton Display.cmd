@echo off
cd /d "%~dp0"
node tools\automaton-render-fix\install.mjs
if errorlevel 1 (
 echo.
 echo Update stopped. Read the message above. Keep your existing files.
)
echo.
pause
