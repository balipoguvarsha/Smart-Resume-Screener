@echo off
title Smart Resume Screener Launcher
echo ========================================================
echo         Starting Smart Resume Screener
echo ========================================================
echo.

echo [1/2] Starting Backend Server on http://127.0.0.1:8000 ...
start "Smart Resume Screener - Backend" cmd /k "python -m uvicorn backend.app.main:app --port 8000 --host 127.0.0.1"

timeout /t 2 >nul

echo [2/2] Starting Frontend Dashboard on http://localhost:5173 ...
cd frontend
start "Smart Resume Screener - Frontend" cmd /k "npm run dev"

timeout /t 3 >nul

echo.
echo Opening your browser to the Dashboard...
start http://localhost:5173

echo.
echo ========================================================
echo   Application is running!
echo   Dashboard URL: http://localhost:5173
echo   API Docs URL:  http://127.0.0.1:8000/docs
echo ========================================================
pause
