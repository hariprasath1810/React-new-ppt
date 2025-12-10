@echo off
echo ========================================
echo Starting SlideFlow AI Backend Server
echo ========================================
echo.

cd backend
call venv\Scripts\activate.bat

echo Checking environment...
if not exist .env (
    echo [ERROR] .env file not found!
    echo Please create backend\.env and add your GEMINI_API_KEY
    pause
    exit /b 1
)

echo Starting FastAPI server...
echo Backend will be available at: http://localhost:8000
echo API Documentation at: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
