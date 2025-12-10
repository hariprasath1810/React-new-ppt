@echo off
echo ========================================
echo SlideFlow AI - Automated Setup Script
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.10+ from https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js is not installed or not in PATH
    echo Please install Node.js 18+ from https://nodejs.org/
    pause
    exit /b 1
)

echo [OK] Python and Node.js are installed
echo.

REM Setup Backend
echo ========================================
echo Setting up Backend...
echo ========================================
cd backend

echo Creating virtual environment...
python -m venv venv

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing Python dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt

echo Creating .env file...
if not exist .env (
    copy .env.example .env
    echo [INFO] Created .env file. Please edit it and add your GEMINI_API_KEY
) else (
    echo [INFO] .env file already exists
)

cd ..

REM Setup Frontend
echo.
echo ========================================
echo Setting up Frontend...
echo ========================================
cd frontend

echo Installing Node dependencies...
call npm install

echo Creating .env file...
if not exist .env (
    copy .env.example .env
    echo [INFO] Created .env file
) else (
    echo [INFO] .env file already exists
)

cd ..

REM Create start scripts
echo.
echo ========================================
echo Creating start scripts...
echo ========================================

REM Backend start script
echo @echo off > start-backend.bat
echo cd backend >> start-backend.bat
echo call venv\Scripts\activate.bat >> start-backend.bat
echo echo Starting Backend Server... >> start-backend.bat
echo uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 >> start-backend.bat

REM Frontend start script
echo @echo off > start-frontend.bat
echo cd frontend >> start-frontend.bat
echo echo Starting Frontend Dev Server... >> start-frontend.bat
echo npm run dev >> start-frontend.bat

REM Combined start script
echo @echo off > start-all.bat
echo echo Starting SlideFlow AI... >> start-all.bat
echo start "Backend Server" cmd /k start-backend.bat >> start-all.bat
echo timeout /t 5 /nobreak ^> nul >> start-all.bat
echo start "Frontend Dev Server" cmd /k start-frontend.bat >> start-all.bat
echo echo. >> start-all.bat
echo echo SlideFlow AI is starting... >> start-all.bat
echo echo Backend: http://localhost:8000 >> start-all.bat
echo echo Frontend: http://localhost:5173 >> start-all.bat
echo echo API Docs: http://localhost:8000/docs >> start-all.bat
echo pause >> start-all.bat

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo IMPORTANT: Before running the application:
echo 1. Edit backend\.env and add your GEMINI_API_KEY
echo    Get your API key from: https://makersuite.google.com/app/apikey
echo.
echo 2. Install LibreOffice from: https://www.libreoffice.org/download/
echo.
echo To start the application:
echo   - Run: start-all.bat (starts both backend and frontend)
echo   - Or run start-backend.bat and start-frontend.bat separately
echo.
echo Access the application at: http://localhost:5173
echo API Documentation at: http://localhost:8000/docs
echo.
pause
