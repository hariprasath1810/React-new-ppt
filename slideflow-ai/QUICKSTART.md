# Quick Start Guide

## Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.10+** - [Download](https://www.python.org/downloads/)
- **Node.js 18+** - [Download](https://nodejs.org/)
- **LibreOffice** - [Download](https://www.libreoffice.org/download/)
- **Google AI Studio API Key** - [Get API Key](https://makersuite.google.com/app/apikey)

## Installation

### 1. Clone or Navigate to Project

```bash
cd d:\Reactflow ppt\slideflow-ai
```

### 2. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
copy .env.example .env

# Edit .env and add your Gemini API key
# GEMINI_API_KEY=your_api_key_here
```

### 3. Frontend Setup

```bash
# Navigate to frontend directory (from project root)
cd ..\frontend

# Install dependencies
npm install

# Create .env file
copy .env.example .env
```

## Running the Application

### Option 1: Development Mode (Recommended for Testing)

**Terminal 1 - Backend:**
```bash
cd backend
venv\Scripts\activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

**Access the application:**
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### Option 2: Docker (Production-like Environment)

```bash
# From project root
docker-compose up -d
```

**Access the application:**
- Frontend: http://localhost
- Backend API: http://localhost:8000

## First Upload

1. Open http://localhost:5173 in your browser
2. Drag and drop a PowerPoint file (PPT or PPTX)
3. Wait for AI processing (typically 20-60 seconds)
4. Explore your interactive ReactFlow presentation!

## Troubleshooting

### LibreOffice Not Found

**Windows:**
- Install LibreOffice from https://www.libreoffice.org/download/
- Add to PATH: `C:\Program Files\LibreOffice\program`

**macOS:**
```bash
brew install libreoffice
```

**Linux:**
```bash
sudo apt-get install libreoffice
```

### Gemini API Errors

- Verify your API key is correct in `backend/.env`
- Check API quota at https://makersuite.google.com/
- Ensure you're using Gemini 2.0 Flash or Pro

### Port Already in Use

**Backend (8000):**
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux
lsof -ti:8000 | xargs kill -9
```

**Frontend (5173):**
```bash
# Change port in frontend/vite.config.ts
server: {
  port: 5174,  // Use different port
}
```

### PDF Conversion Issues

If LibreOffice conversion fails, install pdf2image:

```bash
pip install pdf2image
```

**Windows:** Also install [Poppler](http://blog.alivate.com.au/poppler-windows/)

## Next Steps

- Read the [Architecture Guide](./docs/ARCHITECTURE.md)
- Explore [API Documentation](http://localhost:8000/docs)
- Check out [Agent System](./docs/AGENTS.md)
- Learn about [Customization](./docs/CUSTOMIZATION.md)

## Support

- **Issues:** Create an issue on GitHub
- **Documentation:** See `/docs` folder
- **Examples:** See `/examples` folder

---

**Happy Converting! 🚀**
