@echo off
cd /d "%~dp0"
node tools\lara-pet\install.mjs
if errorlevel 1 (
 echo.
 echo Installation stopped. Keep your existing files and read the message above.
)
echo.
pause
