@echo off
title NianNianJie

echo Starting NianNian Jie...
echo.

echo [1/2] Starting server (this window will stay open)...
start "nian-server" /MIN python run.py

echo [2/2] Waiting 8 seconds for server to start...
timeout /t 8 /nobreak

echo Launching pet and browser...
start http://127.0.0.1:5000
start python pet.py

echo.
echo Done! Keep this window open while using NianNian Jie.
echo Close this window to stop the server.
pause
