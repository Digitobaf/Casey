@echo off
cd /d "%~dp0"
node tools\penny-library\install.mjs . penny-library-resize-v1
if errorlevel 1 echo The resize update stopped. Read the message above.
pause
