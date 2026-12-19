@echo off
cd /d "%~dp0"
node tools\penny-library-navigation\apply.mjs .
if errorlevel 1 echo Update stopped. Read the message above.
pause
