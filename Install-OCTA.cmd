@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>&1
if not errorlevel 1 (
  py -3 scripts\setup_octa.py %*
) else (
  where python >nul 2>&1
  if errorlevel 1 (
    echo Python 3.9+ not found. Download OCTA-Setup-win-x64.exe from the release, or install Python from https://python.org/.
    if "%~1"=="" pause
    exit /b 1
  )
  python scripts\setup_octa.py %*
)
set "result=%errorlevel%"
if "%~1"=="" pause
exit /b %result%
