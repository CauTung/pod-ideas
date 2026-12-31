@echo off
chcp 65001 >nul 2>&1
setlocal DisableDelayedExpansion
pushd "%~dp0" >nul 2>&1

set "JSX_PATH=%CD%\build_psd.jsx"
set "OUT_ARG=%~1"
set "OVERRIDE_FILE=%CD%\._output_override.tmp"
set "SILENT_FILE=%CD%\._silent_run.tmp"

if not "%OUT_ARG%"=="" (
    powershell -NoProfile -Command "[System.IO.File]::WriteAllText($env:OVERRIDE_FILE, $env:OUT_ARG, (New-Object System.Text.UTF8Encoding($false)))"
) else (
    if exist "%OVERRIDE_FILE%" del /f /q "%OVERRIDE_FILE%" >nul 2>&1
)

type nul > "%SILENT_FILE%"

echo [INFO] Running Photoshop Auto-PSD Builder (9 Vintage Colorways, 4500x5100 @ 300 DPI)...
echo [INFO] Script: %JSX_PATH%
powershell -NoProfile -Command "$ps = New-Object -ComObject Photoshop.Application; $ps.DoJavaScriptFile($env:JSX_PATH)"
set "ERR=%ERRORLEVEL%"

if exist "%SILENT_FILE%" del /f /q "%SILENT_FILE%" >nul 2>&1
if exist "%OVERRIDE_FILE%" del /f /q "%OVERRIDE_FILE%" >nul 2>&1

popd >nul 2>&1
exit /b %ERR%
