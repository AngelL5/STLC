@echo off
REM ============================================================
REM  STLC AI Agent - DEVELOPMENT mode (two processes)
REM  Window 1: FastAPI backend on :8000
REM  Window 2: Vite dev server on :5173 (hot reload, proxies /api)
REM  Open http://localhost:5173 while developing.
REM ============================================================
setlocal

set "PY="
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set "PY=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not defined PY ( py -3 --version >nul 2>nul && set "PY=py -3" )
if not defined PY ( python --version >nul 2>nul && set "PY=python" )
if not defined PY (
  echo Python was not found. Install Python 3.10+ from python.org first.
  pause
  exit /b 1
)

start "STLC backend" cmd /k ""%PY%" run_webapp.py"

pushd frontend
if not exist node_modules call npm install --no-fund --no-audit
start "STLC frontend (dev)" cmd /k "npm run dev"
popd

echo.
echo Backend window + frontend dev window started.
echo Open http://localhost:5173 in your browser.
endlocal
