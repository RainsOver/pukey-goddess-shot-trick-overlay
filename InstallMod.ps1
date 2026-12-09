# 安装 / 更新 PukeyBridge 插件到游戏
# 用法：
#   powershell -ExecutionPolicy Bypass -File InstallMod.ps1
#   或先建 game_path.txt 再双击运行
# 可选参数：-GameWin "D:\...\PUKEY_GODDESS_SHOT_TRICK\Binaries\Win64"

param(
    [string]$GameWin = ""
)

$ErrorActionPreference = "Stop"

if (-not $GameWin) {
    $pathFile = Join-Path $PSScriptRoot "game_path.txt"
    if (Test-Path $pathFile) {
        $exe = (Get-Content $pathFile -TotalCount 1).Trim()
        if ($exe) { $GameWin = Split-Path $exe -Parent }
    }
}
if (-not $GameWin) {
    $default = Join-Path ${env:ProgramFiles(x86)} "Steam\steamapps\common\PUKEY_GODDESS_SHOT_TRICK\PUKEY_GODDESS_SHOT_TRICK\Binaries\Win64"
    $GameWin = Read-Host "游戏 Win64 目录（回车使用默认：$default）"
    if (-not $GameWin) { $GameWin = $default }
}
$GameWin = $GameWin.Trim('"')
$ue4ssDir = Join-Path $GameWin "ue4ss"
$modSrc = Join-Path $PSScriptRoot "mod_src\PukeyBridge"
$modDst = Join-Path $ue4ssDir "Mods\PukeyBridge"

if (-not (Test-Path (Join-Path $GameWin "dwmapi.dll"))) {
    Write-Host "[!] 没有检测到 UE4SS（dwmapi.dll）。" -ForegroundColor Yellow
    Write-Host "    请先安装 UE4SS v4.0.0：" -ForegroundColor Yellow
    Write-Host "    https://github.com/UE4SS-RE/RE-UE4SS/releases/download/v4.0.0/UE4SS_v4.0.0.zip" -ForegroundColor Cyan
    Write-Host "    解压后把 dwmapi.dll 和 ue4ss 文件夹放到：$GameWin" -ForegroundColor Yellow
    Read-Host "按回车退出"
    exit 1
}

New-Item -ItemType Directory -Force -Path (Join-Path $modDst "Scripts") | Out-Null
Copy-Item (Join-Path $modSrc "Scripts\main.lua") (Join-Path $modDst "Scripts\main.lua") -Force
Write-Host "[OK] PukeyBridge 已复制到 $modDst" -ForegroundColor Green

# 在 mods.txt 里启用
$modsTxt = Join-Path $ue4ssDir "Mods\mods.txt"
if (Test-Path $modsTxt) {
    $content = Get-Content $modsTxt -Raw
    if ($content -notmatch "PukeyBridge\s*:") {
        if ($content -match "(?m)^Keybinds\s*:\s*1") {
            $content = $content -replace "(?m)^Keybinds\s*:\s*1", "PukeyBridge : 1`r`n`r`nKeybinds : 1"
        } else {
            $content = $content.TrimEnd() + "`r`nPukeyBridge : 1`r`n"
        }
        [System.IO.File]::WriteAllText($modsTxt, $content, (New-Object System.Text.UTF8Encoding $false))
        Write-Host "[OK] mods.txt 已启用 PukeyBridge" -ForegroundColor Green
    } else {
        Write-Host "[OK] mods.txt 已有 PukeyBridge，无需改动" -ForegroundColor Green
    }
} else {
    Write-Host "[!] 未找到 mods.txt，请手动在 ue4ss/Mods/mods.txt 添加 PukeyBridge : 1" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "安装完成。用 StartGameWithOverlay.bat 启动游戏 + 浮窗。" -ForegroundColor Cyan
Read-Host "按回车退出"
