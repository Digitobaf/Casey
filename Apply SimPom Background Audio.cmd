@echo off
cd /d "%~dp0"
node tools\simpom-background-audio\install.mjs
if errorlevel 1 (
 echo.
 echo Update stopped. Keep your existing files and read the message above.
)
echo.
pause
