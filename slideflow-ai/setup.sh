#!/bin/bash

echo "========================================"
echo "SlideFlow AI - Automated Setup Script"
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 is not installed"
    echo "Please install Python 3.10+ from https://www.python.org/downloads/"
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "[ERROR] Node.js is not installed"
    echo "Please install Node.js 18+ from https://nodejs.org/"
    exit 1
fi

echo "[OK] Python and Node.js are installed"
echo ""

# Setup Backend
echo "========================================"
echo "Setting up Backend..."
echo "========================================"
cd backend

echo "Creating virtual environment..."
python3 -m venv venv

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo "Creating .env file..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "[INFO] Created .env file. Please edit it and add your GEMINI_API_KEY"
else
    echo "[INFO] .env file already exists"
fi

cd ..

# Setup Frontend
echo ""
echo "========================================"
echo "Setting up Frontend..."
echo "========================================"
cd frontend

echo "Installing Node dependencies..."
npm install

echo "Creating .env file..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "[INFO] Created .env file"
else
    echo "[INFO] .env file already exists"
fi

cd ..

# Create start scripts
echo ""
echo "========================================"
echo "Creating start scripts..."
echo "========================================"

# Backend start script
cat > start-backend.sh << 'EOF'
#!/bin/bash
cd backend
source venv/bin/activate
echo "Starting Backend Server..."
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
EOF
chmod +x start-backend.sh

# Frontend start script
cat > start-frontend.sh << 'EOF'
#!/bin/bash
cd frontend
echo "Starting Frontend Dev Server..."
npm run dev
EOF
chmod +x start-frontend.sh

# Combined start script
cat > start-all.sh << 'EOF'
#!/bin/bash
echo "Starting SlideFlow AI..."
./start-backend.sh &
BACKEND_PID=$!
sleep 5
./start-frontend.sh &
FRONTEND_PID=$!

echo ""
echo "SlideFlow AI is running!"
echo "Backend: http://localhost:8000"
echo "Frontend: http://localhost:5173"
echo "API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all services"

wait $BACKEND_PID $FRONTEND_PID
EOF
chmod +x start-all.sh

echo ""
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "IMPORTANT: Before running the application:"
echo "1. Edit backend/.env and add your GEMINI_API_KEY"
echo "   Get your API key from: https://makersuite.google.com/app/apikey"
echo ""
echo "2. Install LibreOffice:"
echo "   - macOS: brew install libreoffice"
echo "   - Linux: sudo apt-get install libreoffice"
echo ""
echo "To start the application:"
echo "   ./start-all.sh (starts both backend and frontend)"
echo "   Or run ./start-backend.sh and ./start-frontend.sh separately"
echo ""
echo "Access the application at: http://localhost:5173"
echo "API Documentation at: http://localhost:8000/docs"
echo ""
