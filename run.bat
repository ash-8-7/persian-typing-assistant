@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\pythonw.exe" goto missing_python
if not exist "app\main.py" goto missing_app

start "" /D "%~dp0" "%~dp0.venv\Scripts\pythonw.exe" -m app.main
if errorlevel 1 goto launch_failed
endlocal & exit /b 0

:missing_python
echo Python environment not found in this project folder.
echo Run: py -m venv .venv
 echo Then: .venv\Scripts\python.exe -m pip install -r requirements.txt
pause
endlocal & exit /b 1

:missing_app
echo app\main.py was not found. Make sure run.bat is in the project root.
pause
endlocal & exit /b 1

:launch_failed
echo Windows could not start the app.
pause
endlocal & exit /b 1
