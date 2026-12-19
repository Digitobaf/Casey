@echo off
setlocal
cd /d "%~dp0"
node tools\gratitude-farm\build-animal-motion.mjs
if errorlevel 1 goto failed
echo.
echo Open Gratitude-Farm-Animal-Motion-Mockup.html.
pause
exit /b 0
:failed
echo.
echo The approved outdoor farm was not changed. Read the message above.
pause
exit /b 1
