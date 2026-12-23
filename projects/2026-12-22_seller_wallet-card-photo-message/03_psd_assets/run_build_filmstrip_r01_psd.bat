@echo off
chcp 65001 >nul 2>&1
setlocal DisableDelayedExpansion
pushd "%~dp0" >nul 2>&1

if not "%~1"=="" (
    set "OUT_DIR=%~1"
    powershell -NoProfile -Command "[System.IO.File]::WriteAllText((Join-Path (Get-Location).Path '._output_override.tmp'), $env:OUT_DIR, (New-Object System.Text.UTF8Encoding($false)))"
)

set "JSX_PATH=%CD%\build_filmstrip_r01_wallet_psd.jsx"
echo Dang mo Adobe Photoshop va dung file PSD Filmstrip R01 (1022x1288 @ 300 DPI)...
powershell -NoProfile -Command "$ps = New-Object -ComObject Photoshop.Application; $ps.DoJavaScriptFile($env:JSX_PATH)"
if errorlevel 1 (
    echo [LOI] Khong chay duoc Photoshop COM. Ban co the mo Photoshop -> File -> Scripts -> Browse -> build_filmstrip_r01_wallet_psd.jsx
    pause
    popd >nul 2>&1
    exit /b 1
)
echo [XONG] Kiem tra thu muc ..\04_psd_output\
popd >nul 2>&1
