@echo off
cd /d "%~dp0"
node tools\corkboard\install.mjs
if errorlevel 1 (
 echo.
 echo Installation stopped. Read the message above; your previous files are preserved.
)
echo.
pause
