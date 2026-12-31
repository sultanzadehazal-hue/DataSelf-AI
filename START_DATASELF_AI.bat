@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Creating Python virtual environment...
    py -3.10 -m venv .venv
    if errorlevel 1 (
        echo ERROR: Python 3.10 was not found. Install Python 3.10 and try again.
        pause
        exit /b 1
    )
)

if not exist ".venv\Scripts\python.exe" (
    echo ERROR: Python 3 was not found. Install Python 3.10 and try again.
    pause
    exit /b 1
)

echo Installing or checking required packages...
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Package installation failed. Check your internet connection.
    pause
    exit /b 1
)

if not exist ".env" (
    echo.
    echo NOTE: .env was not found. AI chat will run in demo mode until configured.
    echo To enable cloud AI, copy .env.example to .env and add your API key.
)

echo.
echo Starting DataSelf AI at http://127.0.0.1:8000
start "" http://127.0.0.1:8000
timeout /t 2 /nobreak >nul
.venv\Scripts\python.exe run.py

echo.
echo DataSelf AI has stopped.
pause
