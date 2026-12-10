# 重新构建 PukeySetup.exe（一键安装器）
# 需要：Python 3 + PyInstaller、PukeyOverlay.exe 已构建好、联网下载 UE4SS v4.0.0
param(
    [string]$UE4SSZip = "",
    [string]$Python = "python"
)

$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$payload = Join-Path $root "payload"
$gameDir = Join-Path $payload "game"

if (-not (Test-Path (Join-Path $root "PukeyOverlay.exe"))) {
    throw "缺少 PukeyOverlay.exe：请先运行 PyInstaller 构建浮窗。"
}

if (-not $UE4SSZip) {
    $UE4SSZip = Join-Path $root "UE4SS_v4.0.0.zip"
    if (-not (Test-Path $UE4SSZip)) {
        Invoke-WebRequest -Uri "https://github.com/UE4SS-RE/RE-UE4SS/releases/download/v4.0.0/UE4SS_v4.0.0.zip" -OutFile $UE4SSZip
    }
}

if (Test-Path $payload) { Remove-Item $payload -Recurse -Force }
New-Item -ItemType Directory -Force -Path $gameDir | Out-Null

$tmp = Join-Path $root "ue4ss_tmp"
if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force }
Expand-Archive -Path $UE4SSZip -DestinationPath $tmp -Force
Copy-Item (Join-Path $tmp "dwmapi.dll") $gameDir -Force
Copy-Item (Join-Path $tmp "ue4ss") $gameDir -Recurse -Force
Remove-Item (Join-Path $gameDir "ue4ss\Mods\mods.txt") -Force -ErrorAction SilentlyContinue
Remove-Item (Join-Path $gameDir "ue4ss\UE4SS_SDK_Backends") -Recurse -Force -ErrorAction SilentlyContinue

New-Item -ItemType Directory -Force -Path (Join-Path $gameDir "ue4ss\Mods\PukeyBridge\Scripts") | Out-Null
Copy-Item (Join-Path $root "mod_src\PukeyBridge\Scripts\main.lua") `
    (Join-Path $gameDir "ue4ss\Mods\PukeyBridge\Scripts\main.lua") -Force
Copy-Item (Join-Path $root "PukeyOverlay.exe") $payload -Force

Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue

& $Python -m PyInstaller --noconfirm --clean --onefile --windowed --icon pukey.ico `
    --name PukeySetup --add-data "payload;payload" --add-data "pukey.ico;." pukey_setup.py
Copy-Item (Join-Path $root "dist\PukeySetup.exe") (Join-Path $root "PukeySetup.exe") -Force
Remove-Item (Join-Path $root "build") -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item (Join-Path $root "dist") -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item (Join-Path $root "__pycache__") -Recurse -Force -ErrorAction SilentlyContinue
Write-Host "完成：PukeySetup.exe" -ForegroundColor Green
