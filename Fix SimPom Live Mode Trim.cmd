@echo off
cd /d "%~dp0"
node tools\simpom-live-trim\install.mjs
if errorlevel 1 (
 echo.
 echo Fix stopped. Read the message above; the previous stylesheet is preserved.
)
echo.
pause
