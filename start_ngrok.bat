@echo off
setlocal

echo ======================================
echo    RADARS - Network Setup
echo ======================================
echo.

for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /i "IPv4" ^| findstr /v "127.0.0.1"') do set "PCIP=%%a"
for /f "tokens=*" %%a in ("%PCIP%") do set "PCIP=%%a"
set "PCIP=%PCIP:~0,15%"

echo Your Local Network IP: %PCIP%
echo.
echo IMPORTANT: Your phone must connect to SAME WiFi as this PC
echo.

echo Opening firewall ports...
netsh advfirewall firewall add rule name="RADARS Backend" dir=in action=allow protocol=tcp localport=8080 >nul 2>&1
netsh advfirewall firewall add rule name="RADARS Frontend" dir=in action=allow protocol=tcp localport=5173 >nul 2>&1

echo Starting services...
cd /d "%~dp0backend"
start "RADARS Backend" cmd /k "py -m uvicorn app.main:app --host 0.0.0.0 --port 8080"

cd /d "%~dp0frontend"
start "RADARS Frontend" cmd /k "npm run dev -- --host 0.0.0.0"

timeout /t 4 /nobreak >nul

echo.
echo ======================================
echo    READY TO USE
echo ======================================
echo.
echo On THIS PC, open browser to:
echo   http://localhost:5173
echo.
echo On PHONE (same WiFi), open browser to:
echo   http://%PCIP%:5173
echo.
echo ======================================
echo.
pause