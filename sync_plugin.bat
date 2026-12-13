@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"

echo ============================================================
echo   POD IDEA STUDIO - DONG BO REPO ^& PLUGIN LIVE
echo ============================================================
echo.

echo [1/2] Dang keo code moi nhat tu origin/main...
git pull --rebase origin main
if errorlevel 1 (
    echo.
    echo [LOI] Khong the git pull --rebase origin main.
    echo Kiem tra xem may nay co thay doi chua commit hoac bi xung dot khong:
    echo   git status
    pause
    exit /b 1
)

echo.
echo [2/2] Dang dong bo plugin sang %USERPROFILE%\.gemini\config\plugins\pod-idea-studio ...
set "SRC=%~dp0plugins\pod-idea-studio"
set "DST=%USERPROFILE%\.gemini\config\plugins\pod-idea-studio"

robocopy "%SRC%" "%DST%" /MIR /XD __pycache__ /XF *.pyc
set "RC=%ERRORLEVEL%"
if %RC% GEQ 8 (
    echo.
    echo [LOI] robocopy that bai voi ma loi %RC%.
    pause
    exit /b %RC%
)

set "PLUGIN_VER=unknown"
for /f "tokens=2 delims=:, " %%V in ('findstr /i "\"version\"" "%SRC%\plugin.json"') do set "PLUGIN_VER=%%~V"

echo.
echo ============================================================
echo   [HOAN TAT] Da cap nhat repo ^& plugin pod-idea-studio v%PLUGIN_VER%!
echo   Luu y: Hay mo phien chat Antigravity moi de nap rule/skill moi.
echo ============================================================
echo.
if /i "%~1"=="--no-pause" exit /b 0
pause
endlocal
