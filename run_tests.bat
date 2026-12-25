@echo off
REM ============================================================
REM  STLC AI Agent - run the complete offline test suite
REM  (no network, no AI calls: the AI client is replaced by a fake)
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
%PY% -m unittest discover -s tests -p "test_*.py" -v
pause
