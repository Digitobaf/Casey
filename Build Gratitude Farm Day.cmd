@echo off
setlocal
cd /d "%~dp0"
node tools\gratitude-farm\build-day-sequence.mjs
if errorlevel 1 goto failed
echo.
echo Open Gratitude-Farm.html.
pause
exit /b 0
:failed
echo.
echo Your previous farm files were retained. Read the message above.
pause
exit /b 1
