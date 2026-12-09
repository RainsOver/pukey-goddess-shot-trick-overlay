@echo off
setlocal
set "GAMEEXE="
if exist "%~dp0game_path.txt" set /p GAMEEXE=<"%~dp0game_path.txt"
if defined GAMEEXE goto havepath
set "GAMEEXE=%ProgramFiles(x86)%\Steam\steamapps\common\PUKEY_GODDESS_SHOT_TRICK\PUKEY_GODDESS_SHOT_TRICK\Binaries\Win64\PUKEY_GODDESS_SHOT_TRICK-Win64-Shipping.exe"
:havepath
if exist "%GAMEEXE%" goto launch
echo [ERROR] game exe not found: "%GAMEEXE%"
echo         copy game_path.example.txt to game_path.txt and put your game exe path in it
pause
exit /b 1
:launch
echo Starting game + overlay assistant...
start "" "%GAMEEXE%"
timeout /t 20 /nobreak >nul
call "%~dp0StartOverlay.bat"
