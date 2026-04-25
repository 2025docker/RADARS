@echo off

echo ======================================
echo     RADARS - Stopping Services
echo ======================================
echo.

taskkill /FI "WINDOWTITLE eq RADARS*" /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq *RADARS*" /F >nul 2>&1

echo Stopped!
echo.
pause