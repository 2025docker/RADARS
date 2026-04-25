@echo off
echo ======================================
echo Opening Firewall Ports for RADARS
echo ======================================
echo.

echo Opening port 8080 (Backend)...
netsh advfirewall firewall add rule name="RADARS Backend" dir=in action=allow protocol=tcp localport=8080

echo Opening port 5173 (Frontend)...
netsh advfirewall firewall add rule name="RADARS Frontend" dir=in action=allow protocol=tcp localport=5173

echo.
echo Firewall ports opened!
echo.
echo If still not working, try:
echo 1. Run CMD as Administrator
echo 2. Or temporarily disable firewall:
echo    netsh advfirewall set allprofiles state off
echo.
pause