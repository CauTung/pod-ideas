@echo off
chcp 65001 >nul 2>&1
setlocal DisableDelayedExpansion

set "NO_PAUSE=0"
set "PSD_OUT_OVERRIDE="
set "EXIT_CODE=0"

if /i "%~1"=="--no-pause" goto first_arg_nopause
set "PSD_OUT_OVERRIDE=%~1"
goto check_second_arg
:first_arg_nopause
set "NO_PAUSE=1"

:check_second_arg
if /i "%~2"=="--no-pause" set "NO_PAUSE=1"

pushd "%~dp0" >nul 2>&1
if errorlevel 1 goto pushd_failed

set "PSD_SCRIPT_DIR=%CD%"

powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false); $dir = $env:PSD_SCRIPT_DIR; $override = $env:PSD_OUT_OVERRIDE; $tmp = Join-Path $dir '._output_override.tmp'; $jsx = Join-Path $dir 'build_fullbleed_wallet_psd.jsx'; if ($override) { [System.IO.File]::WriteAllText($tmp, $override, [System.Text.UTF8Encoding]::new($false)); Write-Host ('[INFO] Thu muc xuat PSD tuy chon: ' + $override) } elseif (Test-Path -LiteralPath $tmp) { Remove-Item -LiteralPath $tmp -Force }; if (-not (Test-Path -LiteralPath $jsx)) { Write-Host ('[LOI] Khong tim thay build_fullbleed_wallet_psd.jsx tai: ' + $jsx); exit 1 }; $psExe = $null; $regRoots = @('HKLM:\SOFTWARE\Adobe\Photoshop', 'HKLM:\SOFTWARE\WOW6432Node\Adobe\Photoshop'); $candidates = @(); foreach ($root in $regRoots) { if (Test-Path -LiteralPath $root) { $candidates += Get-ChildItem -LiteralPath $root -ErrorAction SilentlyContinue | Sort-Object { $v = 0.0; if ($_.PSChildName -match '^\d+(\.\d+)?') { $v = [double]$Matches[0] }; $v } -Descending } }; foreach ($k in $candidates) { $p = (Get-ItemProperty -LiteralPath $k.PSPath -Name ApplicationPath -ErrorAction SilentlyContinue).ApplicationPath; if ($p) { $exe = Join-Path $p 'Photoshop.exe'; if (Test-Path -LiteralPath $exe) { $psExe = $exe; break } } }; if (-not $psExe) { $roots = @($env:ProgramFiles, ${env:ProgramFiles(x86)}, 'C:\Program Files', 'D:\Program Files', 'D:\') | Where-Object { $_ } | Select-Object -Unique; $dirs = @(); foreach ($r in $roots) { $adobe = Join-Path $r 'Adobe'; if (Test-Path -LiteralPath $adobe) { $dirs += Get-ChildItem -LiteralPath $adobe -Directory -Filter 'Adobe Photoshop*' -ErrorAction SilentlyContinue } }; foreach ($d in ($dirs | Sort-Object Name -Descending)) { $exe = Join-Path $d.FullName 'Photoshop.exe'; if (Test-Path -LiteralPath $exe) { $psExe = $exe; break } } }; if (-not $psExe) { Write-Host '[LOI] Khong tim thay Adobe Photoshop tren may nay.'; Write-Host 'Hay mo Photoshop thu cong, chon File > Scripts > Browse... va mo file:'; Write-Host ('  ' + $jsx); exit 1 }; Write-Host ('[INFO] Dang mo Photoshop: ' + $psExe); Write-Host ('[INFO] Dang chay script: ' + $jsx); & $psExe $jsx; exit $LASTEXITCODE"
if errorlevel 1 set "EXIT_CODE=%ERRORLEVEL%"
goto finish

:pushd_failed
echo [LOI] Khong the truy cap thu muc chua script: "%~dp0"
set "EXIT_CODE=1"
if "%NO_PAUSE%"=="0" pause
endlocal & exit /b %EXIT_CODE%

:finish
popd >nul 2>&1
if "%EXIT_CODE%"=="0" goto done_ok
if "%NO_PAUSE%"=="0" pause
:done_ok
endlocal & exit /b %EXIT_CODE%
