@echo off
REM Avellaneda-Stoikov Market Making Engine - Windows Quick Start

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║   Avellaneda-Stoikov Market Making Engine - Quick Start    ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

REM Check Python installation
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo Python not found. Please install Python 3.8 or higher
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo Found Python %PYTHON_VERSION%
echo.

REM Create virtual environment
echo Creating virtual environment...
if not exist "venv" (
    python -m venv venv
    echo Virtual environment created
) else (
    echo Virtual environment already exists
)
echo.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo Virtual environment activated
echo.

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip --quiet
echo pip upgraded
echo.

REM Install requirements
echo Installing dependencies...
if exist "requirements.txt" (
    pip install -r requirements.txt --quiet
    echo Dependencies installed successfully
) else (
    echo requirements.txt not found
    pause
    exit /b 1
)
echo.

REM Run Streamlit
echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║              Starting Streamlit Application                 ║
echo ║              Open: http://localhost:8501                    ║
echo ║              Press CTRL+C to stop                           ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

streamlit run avellaneda_stoikov_mm.py

pause
