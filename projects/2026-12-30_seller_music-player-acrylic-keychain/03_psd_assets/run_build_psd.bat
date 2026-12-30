@echo off
chcp 65001 >nul 2>&1
setlocal DisableDelayedExpansion
pushd "%~dp0" >nul 2>&1

set "OUT_OVERRIDE=%~1"
set "OV_FILE=%~dp0._output_override.tmp"
set "JSX_FILE=%~dp0build_psd.jsx"

if not "%OUT_OVERRIDE%"=="" (
    powershell -NoProfile -NonInteractive -Command "[System.IO.File]::WriteAllText($env:OV_FILE, $env:OUT_OVERRIDE, (New-Object System.Text.UTF8Encoding($false)))"
) else (
    if exist "%OV_FILE%" del /f /q "%OV_FILE%" >nul 2>&1
)

echo Running Photoshop JSX Builder: %JSX_FILE%
powershell -NoProfile -NonInteractive -Command "$ps = New-Object -ComObject Photoshop.Application; $ps.DoJavaScriptFile($env:JSX_FILE)"

if exist "%OV_FILE%" del /f /q "%OV_FILE%" >nul 2>&1
echo Done. Check build_psd.log inside output folder.
popd >nul 2>&1
endlocal
