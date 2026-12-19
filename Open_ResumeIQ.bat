@echo off
setlocal EnableDelayedExpansion
title ResumeIQ Launcher

set "PROJECT_DIR=%~dp0"
set "BACKEND_DIR=%PROJECT_DIR%backend"
set "FRONTEND_DIR=%PROJECT_DIR%frontend"

echo ========================================================
echo   Starting ResumeIQ - AI Resume Analyzer ^& Job System
echo ========================================================
echo.

if exist "%BACKEND_DIR%\.venv\Scripts\python.exe" (
    set "PYTHON_REL=.venv\Scripts\python.exe"
) else if exist "%BACKEND_DIR%\venv\Scripts\python.exe" (
    set "PYTHON_REL=venv\Scripts\python.exe"
) else (
    echo [ERROR] Backend virtual environment not found in:
    echo         "%BACKEND_DIR%\.venv\Scripts\python.exe"
    pause
    exit /b 1
)

if not exist "%BACKEND_DIR%\.env" (
    if exist "%BACKEND_DIR%\.env.example" (
        echo [INFO] Creating backend .env from .env.example...
        copy /Y "%BACKEND_DIR%\.env.example" "%BACKEND_DIR%\.env" >nul
    )
)

if not exist "%FRONTEND_DIR%\node_modules" (
    echo [ERROR] Frontend node_modules not found at:
    echo         "%FRONTEND_DIR%\node_modules"
    echo         Run "npm.cmd install" inside "%FRONTEND_DIR%" first.
    pause
    exit /b 1
)

where npm.cmd >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js / npm.cmd was not found in PATH.
    pause
    exit /b 1
)

netstat -ano | findstr /R /C:":5000 .*LISTENING" >nul 2>&1
if errorlevel 1 (
    echo [1/3] Starting Flask Backend Server [Port 5000] in minimized window...
    start "ResumeIQ Backend (Port 5000)" /D "%BACKEND_DIR%" /min cmd /k "%PYTHON_REL% run.py"
) else (
    echo [1/3] Backend Server already listening on Port 5000.
)

netstat -ano | findstr /R /C:":5173 .*LISTENING" >nul 2>&1
if errorlevel 1 (
    echo [2/3] Starting React + Vite Frontend Server [Port 5173] in minimized window...
    start "ResumeIQ Frontend (Port 5173)" /D "%FRONTEND_DIR%" /min cmd /k "npm.cmd run dev"
) else (
    echo [2/3] Frontend Server already listening on Port 5173.
)

echo [3/3] Waiting for backend (5000) and frontend (5173) to become ready...
set "READY=0"
for /L %%i in (1,1,15) do (
    netstat -ano | findstr /R /C:":5000 .*LISTENING" >nul 2>&1
    if not errorlevel 1 (
        netstat -ano | findstr /R /C:":5173 .*LISTENING" >nul 2>&1
        if not errorlevel 1 (
            set "READY=1"
            goto :launch_browser
        )
    )
    ping -n 2 127.0.0.1 >nul
)

:launch_browser
if "!READY!"=="1" (
    echo [OK] Both servers are online!
) else (
    echo [WARN] Servers are still initializing; opening browser now...
)

echo Opening http://localhost:5173 in your default browser...
start "" "http://localhost:5173"

echo.
echo ResumeIQ is running!
echo   Frontend URL : http://localhost:5173
echo   Backend API  : http://127.0.0.1:5000/api/health
echo.
echo Keep the two minimized terminal windows open while using the app.
echo To stop both servers cleanly, run "Close_ResumeIQ.bat".
ping -n 4 127.0.0.1 >nul
endlocal
