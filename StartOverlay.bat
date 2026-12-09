@echo off
if exist "%~dp0PukeyOverlay.exe" goto runexe
if exist "%LOCALAPPDATA%\Programs\Python\Python312\pythonw.exe" goto runlocal
where pythonw >nul 2>nul
if %errorlevel%==0 goto runwhere
where python >nul 2>nul
if %errorlevel%==0 goto runpython
echo [ERROR] PukeyOverlay.exe not found and Python is not installed.
pause
exit /b 1
:runexe
start "" "%~dp0PukeyOverlay.exe"
exit /b 0
:runlocal
start "" "%LOCALAPPDATA%\Programs\Python\Python312\pythonw.exe" "%~dp0pukey_overlay.py"
exit /b 0
:runwhere
start "" pythonw "%~dp0pukey_overlay.py"
exit /b 0
:runpython
start "" python "%~dp0pukey_overlay.py"
exit /b 0
