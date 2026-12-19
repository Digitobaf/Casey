@echo off
cd /d "%~dp0"
node tools\penny-library-return-finish\apply.mjs .
if errorlevel 1 echo Revision stopped. Read the message above.
pause
