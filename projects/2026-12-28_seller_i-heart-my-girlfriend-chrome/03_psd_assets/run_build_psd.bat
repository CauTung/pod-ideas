@echo off
chcp 65001 >nul 2>&1
setlocal DisableDelayedExpansion
pushd "%~dp0" >nul 2>&1

set "TARGET_OUT=%~1"
if not "%TARGET_OUT%"=="" (
    powershell -NoProfile -Command "[System.IO.File]::WriteAllText((Join-Path (Get-Location) '._output_override.tmp'), $env:TARGET_OUT, (New-Object System.Text.UTF8Encoding($false)))"
) else (
    if exist "._output_override.tmp" del /q "._output_override.tmp" >nul 2>&1
)

echo [*] Dang khoi chay Adobe Photoshop de dung 4 file PSD (1.psd..4.psd)...
set "JSX_PATH=%CD%\build_psd.jsx"
powershell -NoProfile -Command "$ps = New-Object -ComObject Photoshop.Application; $ps.DoJavaScriptFile($env:JSX_PATH)"

if exist "._output_override.tmp" del /q "._output_override.tmp" >nul 2>&1
echo [+] Hoan tat! Kiem tra thu muc 04_psd_output\ hoac thu muc dich ban da truyen.
popd >nul 2>&1
pause
