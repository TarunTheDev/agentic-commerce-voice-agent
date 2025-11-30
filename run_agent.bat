@echo off
cd /d "%~dp0backend\src"
echo Starting E-commerce Voice Agent...
echo.
echo Agent running. Press Ctrl+C to stop.
echo.
"%~dp0.venv\Scripts\python.exe" agent.py dev --no-reload
if errorlevel 1 (
    echo.
    echo Agent crashed. Restarting in 3 seconds...
    timeout /t 3 /nobreak >nul
    goto :start
)
:start
"%~dp0.venv\Scripts\python.exe" agent.py dev --no-reload
