@echo off
title AI Radar
setlocal
cd /d "%~dp0"

set "PYCMD="

python -c "import sys; raise SystemExit(0 if sys.version_info >= (3,9) else 1)" >nul 2>nul
if not errorlevel 1 set "PYCMD=python"

if not defined PYCMD (
  py -3 -c "import sys; raise SystemExit(0 if sys.version_info >= (3,9) else 1)" >nul 2>nul
  if not errorlevel 1 set "PYCMD=py -3"
)

rem Optional portable runtime: put python.exe in runtime\python\python.exe
if not defined PYCMD if exist "%~dp0runtime\python\python.exe" set "PYCMD="%~dp0runtime\python\python.exe""

if not defined PYCMD (
  echo.
  echo  [AI Radar] Python 3.9+ was not found.
  echo.
  echo  You can still read the bundled snapshot: close this window and
  echo  double-click index.html.
  echo.
  echo  To update data, install Python 3.9+ and enable "Add to PATH",
  echo  or unzip a portable Python into runtime\python\ in this folder.
  echo.
  echo  See the Chinese guide file in this folder for details.
  echo.
  pause
  exit /b 1
)

echo.
echo  [AI Radar] Fetching latest news, 20-40 seconds...
echo.

%PYCMD% collector.py %*
if errorlevel 1 (
  echo.
  echo  [AI Radar] Update failed. Opening the last snapshot instead.
  echo  Check your network and try again, or just read index.html.
  echo.
  if exist "index.html" start "" "index.html"
  pause
  exit /b 1
)

echo.
echo  [AI Radar] Done. Opening page...
if exist "index.html" start "" "index.html"
endlocal
