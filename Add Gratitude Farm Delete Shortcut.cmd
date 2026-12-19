@echo off
cd /d "%~dp0"
node tools\gratitude-farm\add-delete-days.mjs
if errorlevel 1 echo Diary shortcut update stopped. Read the message above.
pause
