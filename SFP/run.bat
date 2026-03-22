@echo off
setlocal enabledelayedexpansion
echo.
echo ==========================================
echo    STOCK PRICE PREDICTOR - STARTING UP
echo ==========================================
echo.

:: Detect Python
set PYTHON_CMD=python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    set PYTHON_CMD=py
    py --version >nul 2>&1
    if !errorlevel! neq 0 (
        echo [ERROR] Python not found. Please install Python.
        pause
        exit /b
    )
)

echo [1/3] Checking dependencies...
%PYTHON_CMD% -m pip install yfinance fastapi uvicorn requests >nul 2>&1

echo [2/3] Starting Backend...
start "Backend" cmd /c "%PYTHON_CMD% main.py"

echo [3/3] Starting Frontend...
start "Frontend" cmd /c "%PYTHON_CMD% -m http.server 8080"

echo.
echo ==========================================
echo    SUCCESS! Access: http://localhost:8080
echo ==========================================
pause

