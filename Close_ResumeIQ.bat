@echo off
setlocal
title ResumeIQ Stopper

echo ========================================================
echo   Stopping ResumeIQ Servers (Ports 5000 ^& 5173)
echo ========================================================
echo.

set "STOPPED=0"

for /f "tokens=5" %%p in ('netstat -ano ^| findstr /R /C:":5000 .*LISTENING" 2^>nul') do (
    if not "%%p"=="0" (
        echo Stopping Backend process tree [PID %%p on Port 5000]...
        taskkill /PID %%p /T /F >nul 2>&1
        set "STOPPED=1"
    )
)

for /f "tokens=5" %%p in ('netstat -ano ^| findstr /R /C:":5173 .*LISTENING" 2^>nul') do (
    if not "%%p"=="0" (
        echo Stopping Frontend process tree [PID %%p on Port 5173]...
        taskkill /PID %%p /T /F >nul 2>&1
        set "STOPPED=1"
    )
)

taskkill /FI "WINDOWTITLE eq ResumeIQ Backend*" /T /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq ResumeIQ Frontend*" /T /F >nul 2>&1

if "%STOPPED%"=="1" (
    echo.
    echo [OK] ResumeIQ servers have been stopped.
) else (
    echo [INFO] No active ResumeIQ servers were listening on ports 5000 or 5173.
)

ping -n 3 127.0.0.1 >nul
endlocal
