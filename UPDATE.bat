@echo off
setlocal
cd /d "%~dp0" || exit /b 1
where node >nul 2>&1 || (echo Install Node.js 22 LTS or newer from https://nodejs.org/ & goto :fail)
where npm >nul 2>&1 || goto :fail
where git >nul 2>&1 || (echo Git is required for source updates. & goto :fail)
git rev-parse --is-inside-work-tree >nul 2>&1 || (echo Use a Git clone, not a downloaded ZIP. & goto :fail)
for /f "delims=" %%i in ('git branch --show-current') do set "BRANCH=%%i"
if not "%BRANCH%"=="main" (echo Switch to main before updating. & goto :fail)
for /f "delims=" %%i in ('git status --porcelain') do (echo Commit or stash your local changes before updating. & goto :fail)
git pull --ff-only origin main || goto :fail
call npm ci || goto :fail
echo Update complete.
pause
exit /b 0
:fail
echo ARGUS Social operation failed. Review the output above.
pause
exit /b 1
