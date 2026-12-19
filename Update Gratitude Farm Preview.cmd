@echo off
setlocal
cd /d "%~dp0"
node tools\gratitude-farm\build-outdoor.mjs
if errorlevel 1 goto failed
echo.
echo Reopen Gratitude-Farm-Outdoor-Mockup.html to see the update.
echo The previous recognized preview has been backed up.
pause
exit /b 0
:failed
echo.
echo Read the message above. Casey and Lara were not changed.
pause
exit /b 1
