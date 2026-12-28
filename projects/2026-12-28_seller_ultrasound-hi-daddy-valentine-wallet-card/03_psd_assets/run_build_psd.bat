@echo off
chcp 65001 >nul 2>&1
setlocal DisableDelayedExpansion
pushd "%~dp0" >nul 2>&1

set "OUT_ARG=%~1"
if defined OUT_ARG (
    powershell -NoProfile -Command "[System.IO.File]::WriteAllText((Join-Path (Get-Location) '._output_override.tmp'), $env:OUT_ARG, [System.Text.UTF8Encoding]::new($false))"
) else (
    if exist "._output_override.tmp" del /f /q "._output_override.tmp" >nul 2>&1
)

set "PS_EXE="
for %%P in (
    "C:\Program Files\Adobe\Adobe Photoshop 2025\Photoshop.exe"
    "C:\Program Files\Adobe\Adobe Photoshop 2024\Photoshop.exe"
    "C:\Program Files\Adobe\Adobe Photoshop 2023\Photoshop.exe"
    "C:\Program Files\Adobe\Adobe Photoshop 2022\Photoshop.exe"
) do (
    if not defined PS_EXE if exist "%%~P" set "PS_EXE=%%~P"
)

if not defined PS_EXE (
    echo [ERROR] Khong tim thay Adobe Photoshop.exe
    popd >nul 2>&1
    exit /b 1
)

echo [RUN] Launching Photoshop: "%PS_EXE%" -r "%CD%\build_psd.jsx"
start "" "%PS_EXE%" -r "%CD%\build_psd.jsx"
popd >nul 2>&1
exit /b 0
