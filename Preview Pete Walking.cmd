@echo off
setlocal
cd /d "%~dp0"
node tools\gratitude-farm\build-pete-walk.mjs
if errorlevel 1 goto failed
echo.
echo Open Pete-Walking-Comparison.html in this folder.
pause
exit /b 0
:failed
echo.
echo Read the message above. The outdoor mockup was not changed.
pause
exit /b 1
