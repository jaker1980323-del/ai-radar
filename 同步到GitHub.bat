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

%PY% scripts\sync_github.py --message "Update AI Radar from local"
if errorlevel 1 (
  echo.
  echo  Sync failed. Check github-token.txt and your network.
  pause
  exit /b 1
)

echo.
echo  Sync done. GitHub Actions will rebuild the page in 1-3 minutes.
pause
exit /b 0
