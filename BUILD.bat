@echo off
setlocal
cd /d "%~dp0" || exit /b 1
if not exist ".venv\Scripts\python.exe" (echo Run INSTALL.bat first. & goto :fail)
call npm run build || goto :fail
".venv\Scripts\python.exe" -m unittest discover -s tests || goto :fail
".venv\Scripts\python.exe" run.py --smoke-test || goto :fail
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean --windowed --onedir --name ARGUS-Social --distpath release --add-data "dist;dist" run.py || goto :fail
if not exist "release\ARGUS-Social\ARGUS-Social.exe" goto :fail
echo EXE and runtime files are in release\ARGUS-Social. Keep the entire folder.
pause
exit /b 0
:fail
echo Operation failed. Review the output above.
pause
exit /b 1
