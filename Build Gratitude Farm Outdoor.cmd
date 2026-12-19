@echo off
setlocal
cd /d "%~dp0"
node tools\gratitude-farm\build-outdoor.mjs
if errorlevel 1 goto failed
echo.
echo Open Gratitude-Farm-Outdoor-Mockup.html in this folder.
pause
exit /b 0
:failed
echo.
echo Nothing in Casey's Room was changed. Read the message above.
pause
exit /b 1
