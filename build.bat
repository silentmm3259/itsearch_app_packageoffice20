@echo off
setlocal enabledelayedexpansion

echo =======================================
echo   ITSearch Application Builder
echo =======================================

:: Check if Python is installed
python --version >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo Error: Python is not installed or not in PATH
    pause
    exit /b 1
)

:: Create virtual environment
echo Creating virtual environment...
python -m venv venv
if %ERRORLEVEL% neq 0 (
    echo Error: Failed to create virtual environment
    pause
    exit /b 1
)

:: Activate virtual environment and install requirements
echo Installing requirements...
call venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements-full.txt
if %ERRORLEVEL% neq 0 (
    echo Error: Failed to install requirements
    pause
    exit /b 1
)

:: Build the executable
echo Building executable...
python build.py
if %ERRORLEVEL% neq 0 (
    echo Error: Build failed
    pause
    exit /b 1
)

echo.
echo =======================================
echo   Build completed successfully!
echo   The executable is in the 'dist' folder.
echo =======================================

pause
