@echo off
echo ======================================
echo RADARS - Network Access Fix
echo ======================================
echo.

echo Step 1: Disable Windows Firewall (allow all connections)...
netsh advfirewall set allprofiles state off
echo DONE

echo.
echo Step 2: Starting Backend on 0.0.0.0:8080...
cd /d "%~dp0backend"
start cmd /k "py -m uvicorn app.main:app --host 0.0.0.0 --port 8080"

timeout /t 3 /nobreak >nul

echo Step 3: Starting Frontend on 0.0.0.0:5173...
cd /d "%~dp0frontend"
start cmd /k "npm run dev -- --host 0.0.0.0"

echo.
echo ======================================
echo NOW TEST ON PHONE:
echo.
echo 1. Make sure phone is on SAME WiFi as PC
echo 2. Find your PC IP: ipconfig
echo    (look for IPv4 Address like 192.168.1.x)
echo 3. On phone browser, go to:
echo    http://YOUR_IP:5173
echo.
echo If still not work, check firewall again:
echo    netsh advfirewall set allprofiles state off
echo ======================================
pause