@echo off
echo ======================================
echo Fixing RADARS Network Access
echo ======================================
echo.

echo Step 1: Disabling Windows Firewall (temporary)...
netsh advfirewall set allprofiles state off
echo DONE - Firewall disabled
echo.

echo Step 2: Starting Backend...
cd /d "%~dp0backend"
start "RADARS Backend" cmd /k "py -m uvicorn app.main:app --host 0.0.0.0 --port 8080"

timeout /t 3 /nobreak >nul

echo Step 3: Starting Frontend...
cd /d "%~dp0frontend"
start "RADARS Frontend" cmd /k "npm run dev -- --host 0.0.0.0"

echo.
echo ======================================
echo DONE! Access from phone now:
echo   http://YOUR_PC_IP_ADDRESS:5173
echo.
echo Find your IP: ipconfig
echo ======================================
echo.
echo After testing, re-enable firewall:
echo   netsh advfirewall set allprofiles state on
echo.
pause