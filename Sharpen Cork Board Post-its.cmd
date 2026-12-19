@echo off
cd /d "%~dp0"
node tools\corkboard\sharpen-postits.mjs
if errorlevel 1 (
 echo.
 echo Update stopped. Read the message above; your previous files are preserved.
)
echo.
pause
