@echo off
cd /d "%~dp0"
node tools\apply-casey-house-archive.mjs
if errorlevel 1 echo Update stopped. Read the message above.
pause
