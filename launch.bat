@echo off
title AI Background Studio

:: ── First run: create venv and install deps ───────────────────────────────────
if exist "venv\Scripts\streamlit.exe" goto launch

echo.
echo  Setting up for first time, please wait...
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo  Python not found. Download from https://python.org
    pause & exit /b 1
)

python -m venv venv
call venv\Scripts\activate.bat
pip install -r requirements.txt -q
goto launch

:launch
:: ── Fast launch ───────────────────────────────────────────────────────────────
call venv\Scripts\activate.bat

:: Open browser after 3s while streamlit boots
start "" /B cmd /C "timeout /t 3 >nul & start http://localhost:8501"

:: Launch Streamlit silently
streamlit run app.py --server.headless true --server.port 8501 --server.fileWatcherType none
