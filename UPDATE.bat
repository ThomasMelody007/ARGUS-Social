@echo off
setlocal
cd /d "%~dp0" || exit /b 1
where git >nul 2>&1 || (echo Git is required for source updates. & goto :fail)
git rev-parse --is-inside-work-tree >nul 2>&1 || (echo Use a Git clone, not a ZIP. & goto :fail)
for /f "delims=" %%i in ('git branch --show-current') do set "BRANCH=%%i"
if not "%BRANCH%"=="main" (echo Switch to main before updating. & goto :fail)
for /f "delims=" %%i in ('git status --porcelain') do (echo Commit or stash changes before updating. & goto :fail)
git pull --ff-only origin main || goto :fail
call INSTALL.bat || goto :fail
exit /b 0
:fail
echo Operation failed. Review the output above.
pause
exit /b 1
