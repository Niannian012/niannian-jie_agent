@echo off
title NianNianJie

echo ===================================
echo   NianNian Jie - Starting...
echo ===================================
echo.

echo [1/3] Starting server...
start "nian-server" /MIN python run.py

echo [2/3] Waiting for server...
:waitloop
ping -n 4 127.0.0.1 >nul
powershell -Command "try {$r=Invoke-WebRequest 'http://127.0.0.1:5000/api/emotion' -UseBasicParsing -TimeoutSec 3; exit 0} catch {exit 1}" >nul 2>&1
if %errorlevel% neq 0 goto waitloop

echo [3/3] Launching pet and browser...
start http://127.0.0.1:5000
start python pet.py

echo.
echo Done! NianNian Jie is ready.
exit
