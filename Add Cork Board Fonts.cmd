@echo off
cd /d "%~dp0"
node tools\corkboard\add-note-fonts.mjs
if errorlevel 1 echo Font update stopped. Read the message above.
pause
