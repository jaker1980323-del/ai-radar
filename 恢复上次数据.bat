@echo off
setlocal
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
  where py >nul 2>nul
  if errorlevel 1 (
    echo Python not found. Install Python 3.9+ first.
    pause
    exit /b 1
  )
  set "PY=py -3"
) else (
  set "PY=python"
)

echo.
echo  Restore data.js / data.json from the newest backup in backup\.
echo  The current data will be replaced.
echo.
choice /C YN /M "Continue"
if errorlevel 2 exit /b 0

%PY% scripts\restore_backup.py
if errorlevel 1 (
  echo.
  echo  Restore failed. Check backup\ and try again.
  pause
  exit /b 1
)

echo.
if exist "index.html" start "" "index.html"
pause
exit /b 0
