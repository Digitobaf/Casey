@echo off
cd /d "%~dp0"
node tools\gratitude-farm\fix-title-heart.mjs
if errorlevel 1 echo Title-heart correction stopped. Read the message above.
pause
