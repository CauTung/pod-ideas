@echo off
chcp 65001 >nul 2>&1
setlocal DisableDelayedExpansion

set "NO_PAUSE=0"
set "SKIP_PULL=0"
set "RUN_DOCTOR=0"
set "EXIT_CODE=0"

pushd "%~dp0" >nul 2>&1
if errorlevel 1 goto pushd_failed

set "SYNC_REPO_DIR=%CD%"

:parse_args
if "%~1"=="" goto args_done
if /i "%~1"=="--no-pause" set "NO_PAUSE=1"
if /i "%~1"=="--skip-pull" set "SKIP_PULL=1"
if /i "%~1"=="--doctor" set "RUN_DOCTOR=1"
shift /1
goto parse_args
:args_done

echo ============================================================
echo   POD IDEA STUDIO - DONG BO REPO ^& PLUGIN LIVE
echo ============================================================
echo.

if "%SKIP_PULL%"=="1" goto skip_pull

echo [1/2] Dang keo code moi nhat tu origin...
where git >nul 2>&1
if errorlevel 1 goto git_missing

git rev-parse --is-inside-work-tree >nul 2>&1
if errorlevel 1 goto not_git_repo

set "BRANCH=main"
for /f "delims=" %%B in ('git rev-parse --abbrev-ref HEAD 2^>nul') do set "BRANCH=%%B"
if /i "%BRANCH%"=="HEAD" set "BRANCH=main"

git pull --rebase origin "%BRANCH%"
if errorlevel 1 goto pull_failed
goto step2

:skip_pull
echo [1/2] Bo qua git pull (--skip-pull).
goto step2

:git_missing
echo.
echo [LOI] Khong tim thay git trong PATH.
set "EXIT_CODE=1"
goto finish

:not_git_repo
echo.
echo [LOI] Thu muc hien tai khong phai Git repository.
set "EXIT_CODE=1"
goto finish

:pull_failed
echo.
echo [LOI] Khong the git pull --rebase origin %BRANCH%.
echo Kiem tra xem may nay co thay doi chua commit hoac bi xung dot khong:
echo   git status
set "EXIT_CODE=1"
goto finish

:step2
echo.
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false); $src = Join-Path $env:SYNC_REPO_DIR 'plugins\pod-idea-studio'; $dst = Join-Path $env:USERPROFILE '.gemini\config\plugins\pod-idea-studio'; if (-not (Test-Path -LiteralPath $src)) { Write-Host ('[LOI] Khong tim thay thu muc plugin nguon: ' + $src); exit 1 }; $parent = Split-Path -Parent $dst; if ($parent -and -not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent -Force | Out-Null }; Write-Host ('[2/2] Dang dong bo plugin sang ' + $dst + ' ...'); & robocopy $src $dst /MIR /XD __pycache__ /XF *.pyc; $rc = $LASTEXITCODE; if ($rc -ge 8) { Write-Host ''; Write-Host ('[LOI] robocopy that bai voi ma loi ' + $rc + '.'); exit $rc }; $ver = 'unknown'; $manifest = Join-Path $src 'plugin.json'; if (Test-Path -LiteralPath $manifest) { try { $raw = [System.IO.File]::ReadAllText($manifest, [System.Text.Encoding]::UTF8); $ver = ($raw | ConvertFrom-Json).version; if (-not $ver) { $ver = 'unknown' } } catch { $q = [char]34; $pat = $q + 'version' + $q + '\s*:\s*' + $q + '([^' + $q + ']+)' + $q; if ($raw -match $pat) { $ver = $Matches[1] } } }; Write-Host ''; Write-Host '============================================================'; Write-Host ('  [HOAN TAT] Da cap nhat repo & plugin pod-idea-studio v' + $ver + '!'); Write-Host '  Luu y: Hay mo phien chat Antigravity moi de nap rule/skill moi.'; Write-Host '============================================================'; exit 0"
if errorlevel 1 set "EXIT_CODE=%ERRORLEVEL%"
if "%EXIT_CODE%"=="0" if "%RUN_DOCTOR%"=="1" goto run_doctor
goto finish

:run_doctor
echo.
echo [DOCTOR] Dang chay kiem tra suc khoe plugin va kho pod-ideas...
python "scripts\test_plugin_health.py" --doctor
if errorlevel 1 set "EXIT_CODE=%ERRORLEVEL%"
goto finish

:pushd_failed
echo [LOI] Khong the truy cap thu muc chua script: "%~dp0"
set "EXIT_CODE=1"
if "%NO_PAUSE%"=="0" pause
endlocal & exit /b %EXIT_CODE%

:finish
popd >nul 2>&1
echo.
if "%NO_PAUSE%"=="0" pause
endlocal & exit /b %EXIT_CODE%
