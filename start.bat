@echo off
setlocal enabledelayedexpansion

echo ======================================
echo     RADARS - Starting Services
echo ======================================
echo.

for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /i "IPv4" ^| findstr /v "127.0.0.1"') do set PCIP=%%a

echo Your Local IP: %PCIP%
echo Use this IP to access from other devices on same WiFi
echo.

taskkill /FI "WINDOWTITLE eq RADARS*" /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq *RADARS*" /F >nul 2>&1
timeout /t 1 /nobreak >nul

cd /d "%~dp0backend"
echo Starting Backend on 0.0.0.0:8080
start "RADARS Backend" cmd /k "py -3.11 -m uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload"

timeout /t 3 /nobreak >nul

cd /d "%~dp0frontend"
echo Starting Frontend on 0.0.0.0:5173
start "RADARS Frontend" cmd /k "npm run dev -- --host 0.0.0.0"

echo.
echo ======================================
echo Services Started!
echo.
echo Open browser on this PC:
echo   http://localhost:5173
echo.
echo Open browser on phone (same WiFi):
echo   http://%PCIP%:5173
echo.
echo ======================================
pause