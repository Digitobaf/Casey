@echo off
cd /d "%~dp0"
node assets\preview-server.mjs
if errorlevel 1 echo Could not open The Penny Library. Read the message above.
pause
