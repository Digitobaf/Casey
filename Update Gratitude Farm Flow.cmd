@echo off
cd /d "%~dp0"
node tools\gratitude-farm\update-flow.mjs
if errorlevel 1 echo Farm flow update stopped. Read the message above.
pause
