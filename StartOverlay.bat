@echo off
setlocal

if exist "%~dp0PukeyOverlay.exe" (
  start "" "%~dp0PukeyOverlay.exe"
  exit /b 0
)

where pythonw >nul 2>nul
if %errorlevel%==0 (
  start "" pythonw "%~dp0pukey_overlay.py"
  exit /b 0
)

where python >nul 2>nul
if %errorlevel%==0 (
  start "" python "%~dp0pukey_overlay.py"
  exit /b 0
)

echo [ERROR] PukeyOverlay.exe not found and Python is not installed.
pause
