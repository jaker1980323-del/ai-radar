@echo off
setlocal
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
  where py >nul 2>nul
  if errorlevel 1 (
    echo Python not found. Install Python 3.9+ first.
    exit /b 1
  )
  set "PY=py -3"
) else (
  set "PY=python"
)

echo [%date% %time%] start>>publish.log
%PY% collector.py --fresh>>publish.log 2>&1
if errorlevel 1 goto fail
%PY% scripts\build_singlefile.py>>publish.log 2>&1
if errorlevel 1 goto fail
%PY% scripts\deploy_netlify.py>>publish.log 2>&1
if errorlevel 1 goto fail
echo [%date% %time%] done>>publish.log
exit /b 0

:fail
echo [%date% %time%] failed>>publish.log
exit /b 1
