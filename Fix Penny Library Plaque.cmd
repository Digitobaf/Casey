@echo off
cd /d "%~dp0"
node tools\penny-library-plaque-fix\apply.mjs .
if errorlevel 1 echo Fix stopped. Read the message above.
pause
