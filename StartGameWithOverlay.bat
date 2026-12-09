@echo off
setlocal
set "GAMEEXE="

rem 1) 优先读 game_path.txt（一行，游戏 exe 的完整路径）
if exist "%~dp0game_path.txt" set /p GAMEEXE=<"%~dp0game_path.txt"

rem 2) 否则用默认 Steam 安装位置
if not defined GAMEEXE set "GAMEEXE=%ProgramFiles(x86)%\Steam\steamapps\common\PUKEY_GODDESS_SHOT_TRICK\PUKEY_GODDESS_SHOT_TRICK\Binaries\Win64\PUKEY_GODDESS_SHOT_TRICK-Win64-Shipping.exe"

if not exist "%GAMEEXE%" (
  echo [ERROR] game exe not found: %GAMEEXE%
  echo         copy game_path.example.txt to game_path.txt and put your game exe path in it
  pause
  exit /b 1
)

echo Starting game + overlay assistant...
start "" "%GAMEEXE%"
timeout /t 20 /nobreak >nul
call "%~dp0StartOverlay.bat"
