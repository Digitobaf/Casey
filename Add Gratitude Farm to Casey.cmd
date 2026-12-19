@echo off
cd /d "%~dp0"
node tools\gratitude-farm\install-casey.mjs
if errorlevel 1 echo Farm integration stopped. Read the message above.
pause
