@echo off
setlocal
cd /d "%~dp0" || exit /b 1
where node >nul 2>&1 || (echo Install Node.js 22 LTS or newer from https://nodejs.org/ & goto :fail)
where npm >nul 2>&1 || goto :fail
if not exist "node_modules\.bin\electron.cmd" (echo Run INSTALL.bat first. & goto :fail)
call npm start || goto :fail
exit /b 0
:fail
echo ARGUS Social operation failed. Review the output above.
pause
exit /b 1
