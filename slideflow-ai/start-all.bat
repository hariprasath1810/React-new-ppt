@echo off
echo ========================================
echo Starting SlideFlow AI - Full Stack
echo ========================================
echo.

echo Starting Backend Server...
start "SlideFlow Backend" cmd /k "cd /d %~dp0 && start-backend.bat"

echo Waiting 5 seconds for backend to start...
timeout /t 5 /nobreak > nul

echo Starting Frontend Server...
start "SlideFlow Frontend" cmd /k "cd /d %~dp0 && start-frontend.bat"

echo.
echo ========================================
echo SlideFlow AI is starting!
echo ========================================
echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:5173
echo API Docs: http://localhost:8000/docs
echo.
echo Two terminal windows have been opened:
echo   1. Backend Server (FastAPI)
echo   2. Frontend Server (Vite)
echo.
echo Close those windows to stop the servers.
echo.
pause
