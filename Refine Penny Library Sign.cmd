@echo off
cd /d "%~dp0"
node tools\penny-library-small-plaque\apply.mjs .
if errorlevel 1 echo Revision stopped. Read the message above.
pause
