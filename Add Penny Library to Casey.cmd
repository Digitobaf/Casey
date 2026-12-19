@echo off
cd /d "%~dp0"
node tools\penny-library\install.mjs
if errorlevel 1 echo Penny Library installation stopped. Read the message above.
pause
