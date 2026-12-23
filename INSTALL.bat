@echo off
setlocal
cd /d "%~dp0" || exit /b 1
where py >nul 2>&1 || (echo Install Python 3.12 and its Windows launcher. & goto :fail)
where npm >nul 2>&1 || (echo Install Node.js 22 LTS to compile the interface. & goto :fail)
if not exist ".venv\Scripts\python.exe" (py -3.12 -m venv .venv || goto :fail)
".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto :fail
call npm ci || goto :fail
call npm run build || goto :fail
echo Installation complete. Launch RUN.bat.
pause
exit /b 0
:fail
echo Operation failed. Review the output above.
pause
exit /b 1
