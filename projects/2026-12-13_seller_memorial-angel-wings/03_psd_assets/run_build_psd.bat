@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"

if not "%~1"=="" (
    > "%~dp0._output_override.tmp" echo %~1
    echo [INFO] Thu muc xuat PSD tuy chon: %~1
) else (
    if exist "%~dp0._output_override.tmp" del /q "%~dp0._output_override.tmp"
)

set "PS_EXE="

for /f "tokens=2*" %%A in ('reg query "HKLM\SOFTWARE\Adobe\Photoshop" /s /v ApplicationPath 2^>nul ^| findstr /i "ApplicationPath"') do (
    if exist "%%BPhotoshop.exe" set "PS_EXE=%%BPhotoshop.exe"
)

if not defined PS_EXE (
    for %%D in ("C:\Program Files\Adobe" "D:\Program Files\Adobe" "D:\Adobe") do (
        if exist %%D (
            for /d %%P in ("%%~D\Adobe Photoshop*") do (
                if exist "%%~P\Photoshop.exe" set "PS_EXE=%%~P\Photoshop.exe"
            )
        )
    )
)

if not defined PS_EXE (
    echo [LOI] Khong tim thay Adobe Photoshop tren may nay.
    echo Hay mo Photoshop thu cong, chon File ^> Scripts ^> Browse... va mo file:
    echo   "%~dp0build_psd.jsx"
    pause
    exit /b 1
)

echo [INFO] Dang mo Photoshop: "%PS_EXE%"
echo [INFO] Dang chay script: "%~dp0build_psd.jsx"
"%PS_EXE%" "%~dp0build_psd.jsx"
endlocal
