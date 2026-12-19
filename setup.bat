@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
 python -c "import sys;sys.exit(sys.version_info[:2] != (3,13))"
 if errorlevel 1 (
  echo Install Python 3.13 on PATH and retry.
  exit /b 1
 )
 python -m venv .venv
 if errorlevel 1 exit /b 1
)
.venv\Scripts\python.exe -m pip install --no-compile -r requirements.txt
if errorlevel 1 (
 echo Installation failed. Check the connection and Python version.
 exit /b 1
)
.venv\Scripts\python.exe -m pip check
