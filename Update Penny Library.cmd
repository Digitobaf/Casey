@echo off
cd /d "%~dp0"
node tools\penny-library-cosmetic\apply-update.mjs .
if errorlevel 1 echo Update stopped. Read the message above.
pause
