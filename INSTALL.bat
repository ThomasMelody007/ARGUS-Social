@echo off
setlocal
cd /d "%~dp0" || exit /b 1
where node >nul 2>&1 || (echo Install Node.js 22 LTS or newer from https://nodejs.org/ & goto :fail)
where npm >nul 2>&1 || goto :fail
echo Installing ARGUS Social dependencies...
call npm ci || goto :fail
echo Installation complete. Run RUN.bat to launch.
pause
exit /b 0
:fail
echo ARGUS Social operation failed. Review the output above.
pause
exit /b 1
