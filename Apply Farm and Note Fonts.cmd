@echo off
cd /d "%~dp0"
node tools\corkboard\add-note-fonts.mjs
if errorlevel 1 goto stopped
node tools\gratitude-farm\install-casey.mjs
if errorlevel 1 goto stopped
echo Both updates are installed. Restart the existing Start AIM launcher and reload Casey.
goto done
:stopped
echo The update stopped. Read the messages above. Successful steps have their own backups.
:done
pause
