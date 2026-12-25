@echo off
REM ============================================================
REM  STLC AI Agent - start the local web application
REM  Serves the app at http://localhost:8000 (backend + built UI)
REM ============================================================
setlocal
title STLC AI Agent

set "PY="
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set "PY=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not defined PY ( py -3 --version >nul 2>nul && set "PY=py -3" )
if not defined PY ( python --version >nul 2>nul && set "PY=python" )
if not defined PY (
  echo Python was not found. Install Python 3.10+ from python.org first.
  pause
  exit /b 1
)

if not exist "frontend\dist\index.html" (
  echo Frontend build not found - building it now...
  pushd frontend
  if not exist node_modules call npm install --no-fund --no-audit
  call npm run build
  popd
)

%PY% run_webapp.py
pause
