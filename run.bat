@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
 echo Run setup.bat first.
 exit /b 1
)
.venv\Scripts\python.exe -c "import streamlit,pandas"
if errorlevel 1 (
 echo Packages unavailable. Run setup.bat again.
 exit /b 1
)
.venv\Scripts\python.exe -m streamlit run app.py %*
if errorlevel 1 (
 echo Check the port or try run.bat --server.port 8565
 exit /b 1
)
