@echo off
setlocal
cd /d "%~dp0" || exit /b 1
if not exist ".venv\Scripts\python.exe" (echo Run INSTALL.bat first. & goto :fail)
if not exist "dist\index.html" (echo Run INSTALL.bat first. & goto :fail)
".venv\Scripts\python.exe" run.py || goto :fail
exit /b 0
:fail
echo Operation failed. Review the output above.
pause
exit /b 1
