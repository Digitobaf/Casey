@echo off
cd /d "%~dp0"
echo Applying Cork Board revisions...
node tools\corkboard\apply-revisions.mjs
if errorlevel 1 (
 echo.
 echo The update could not be verified. Read the result above or Cork Board Update Result.txt.
)
echo.
pause
