# 🚀 SlideFlow AI - Complete Setup & Deployment Guide

## 📋 Table of Contents
1. [Prerequisites](#prerequisites)
2. [Local Development Setup](#local-development-setup)
3. [Configuration](#configuration)
4. [Running the Application](#running-the-application)
5. [Testing](#testing)
6. [Docker Deployment](#docker-deployment)
7. [Production Deployment](#production-deployment)
8. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required Software

#### 1. Python 3.10 or higher
```bash
# Check Python version
python --version

# Should output: Python 3.10.x or higher
```
**Download:** https://www.python.org/downloads/

#### 2. Node.js 18 or higher
```bash
# Check Node version
node --version

# Should output: v18.x.x or higher
```
**Download:** https://nodejs.org/

#### 3. LibreOffice
**Windows:**
- Download from: https://www.libreoffice.org/download/
- Install to default location: `C:\Program Files\LibreOffice`
- Add to PATH: `C:\Program Files\LibreOffice\program`

**macOS:**
```bash
brew install libreoffice
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install libreoffice
```

#### 4. Google Gemini API Key
1. Visit: https://makersuite.google.com/app/apikey
2. Sign in with Google account
3. Click "Create API Key"
4. Copy and save your API key securely

### Optional Software

- **Docker Desktop** (for containerized deployment)
- **Git** (for version control)
- **VS Code** (recommended IDE)

---

## Local Development Setup

### Step 1: Navigate to Project Directory

```bash
cd "d:\Reactflow ppt\slideflow-ai"
```

### Step 2: Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows (PowerShell):
venv\Scripts\Activate.ps1
# Windows (CMD):
venv\Scripts\activate.bat
# macOS/Linux:
source venv/bin/activate

# Upgrade pip
python -m pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt

# Create .env file from example
copy .env.example .env
# macOS/Linux: cp .env.example .env
```

### Step 3: Configure Backend Environment

Edit `backend/.env` file:

```env
# REQUIRED: Add your Gemini API key
GEMINI_API_KEY=your_actual_api_key_here

# Optional: Customize these settings
ENVIRONMENT=development
GEMINI_MODEL_VISION=gemini-2.0-flash-exp
GEMINI_MODEL_TEXT=gemini-2.0-flash-exp
MAX_FILE_SIZE=104857600
MAX_SLIDES=200
PARALLEL_AGENTS=true
LOG_LEVEL=INFO
```

### Step 4: Frontend Setup

```bash
# Navigate to frontend (from project root)
cd ..\frontend

# Install dependencies
npm install

# Create .env file
copy .env.example .env
# macOS/Linux: cp .env.example .env
```

### Step 5: Configure Frontend Environment

Edit `frontend/.env` file:

```env
VITE_API_URL=http://localhost:8000
```

---

## Running the Application

### Development Mode (Recommended for Testing)

You'll need **two terminal windows**:

#### Terminal 1: Backend Server

```bash
cd backend
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

#### Terminal 2: Frontend Dev Server

```bash
cd frontend
npm run dev
```

**Expected Output:**
```
VITE v5.0.12  ready in 500 ms

➜  Local:   http://localhost:5173/
➜  Network: use --host to expose
```

### Access the Application

- **Frontend:** http://localhost:5173
- **Backend API:** http://localhost:8000
- **API Docs (Swagger):** http://localhost:8000/docs
- **API Docs (ReDoc):** http://localhost:8000/redoc

---

## Testing

### Backend Tests

```bash
cd backend
venv\Scripts\activate
pytest

# With coverage report
pytest --cov=app --cov-report=html

# View coverage report
# Open htmlcov/index.html in browser
```

### Frontend Tests (if implemented)

```bash
cd frontend
npm test
```

### Manual Testing

1. Open http://localhost:5173
2. Upload a sample PowerPoint file
3. Wait for processing (20-60 seconds)
4. Verify ReactFlow visualization appears
5. Test interactions (zoom, pan, node selection)
6. Try exporting as JSON

---

## Docker Deployment

### Prerequisites
- Docker Desktop installed and running

### Build and Run with Docker Compose

```bash
# From project root
cd "d:\Reactflow ppt\slideflow-ai"

# Create .env file for Docker
# Copy backend/.env.example to .env in project root
copy backend\.env.example .env

# Edit .env and add your GEMINI_API_KEY

# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Access Dockerized Application

- **Frontend:** http://localhost
- **Backend API:** http://localhost:8000

### Docker Commands

```bash
# Rebuild after code changes
docker-compose build

# Restart specific service
docker-compose restart backend

# View service status
docker-compose ps

# Remove all containers and volumes
docker-compose down -v
```

---

## Production Deployment

### Option 1: Cloud Run (Google Cloud)

```bash
# Install Google Cloud SDK
# https://cloud.google.com/sdk/docs/install

# Login
gcloud auth login

# Set project
gcloud config set project YOUR_PROJECT_ID

# Deploy backend
cd backend
gcloud run deploy slideflow-backend \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY=your_key

# Deploy frontend
cd ../frontend
npm run build
# Upload dist/ to Cloud Storage or Cloud Run
```

### Option 2: VPS (DigitalOcean, AWS, etc.)

```bash
# SSH into your server
ssh user@your-server-ip

# Clone repository
git clone https://github.com/your-repo/slideflow-ai.git
cd slideflow-ai

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Configure environment
cp backend/.env.example .env
nano .env  # Add your GEMINI_API_KEY

# Start services
docker-compose up -d

# Setup Nginx reverse proxy (optional)
sudo apt-get install nginx
# Configure nginx to proxy to localhost:80
```

### Option 3: Kubernetes

See `deployment/kubernetes/` directory for manifests.

---

## Configuration

### Backend Configuration (`backend/.env`)

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `GEMINI_API_KEY` | Google Gemini API key | - | ✅ Yes |
| `ENVIRONMENT` | Environment (development/production) | development | No |
| `MAX_FILE_SIZE` | Max upload size in bytes | 104857600 (100MB) | No |
| `MAX_SLIDES` | Max slides per presentation | 200 | No |
| `PARALLEL_AGENTS` | Process slides in parallel | true | No |
| `LOG_LEVEL` | Logging level | INFO | No |
| `CORS_ORIGINS` | Allowed CORS origins | localhost:5173 | No |

### Frontend Configuration (`frontend/.env`)

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `VITE_API_URL` | Backend API URL | http://localhost:8000 | Yes |

---

## Troubleshooting

### Issue: "LibreOffice not found"

**Solution:**
1. Verify LibreOffice is installed
2. Add to system PATH
3. Restart terminal/IDE
4. Test: `soffice --version`

### Issue: "Gemini API error: Invalid API key"

**Solution:**
1. Verify API key in `.env` file
2. Check for extra spaces or quotes
3. Ensure key is active at https://makersuite.google.com/
4. Check API quota hasn't been exceeded

### Issue: "Port 8000 already in use"

**Solution:**
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux
lsof -ti:8000 | xargs kill -9

# Or change port in backend/.env
PORT=8001
```

### Issue: "Module not found" errors

**Solution:**
```bash
# Backend
cd backend
venv\Scripts\activate
pip install -r requirements.txt

# Frontend
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Issue: "PDF conversion failed"

**Solution:**
```bash
# Install pdf2image
pip install pdf2image

# Windows: Install Poppler
# Download from: http://blog.alivate.com.au/poppler-windows/
# Add to PATH

# macOS
brew install poppler

# Linux
sudo apt-get install poppler-utils
```

### Issue: Frontend can't connect to backend

**Solution:**
1. Verify backend is running on port 8000
2. Check `VITE_API_URL` in `frontend/.env`
3. Check CORS settings in `backend/.env`
4. Clear browser cache
5. Check browser console for errors

### Issue: Slow processing

**Solution:**
1. Enable parallel processing: `PARALLEL_AGENTS=true`
2. Use faster Gemini model: `GEMINI_MODEL_VISION=gemini-2.0-flash-exp`
3. Reduce max slides: `MAX_SLIDES=50`
4. Check internet connection speed
5. Monitor Gemini API quota

---

## Performance Optimization

### Backend
- Enable parallel agent processing
- Use Redis for job queue (optional)
- Implement caching for repeated requests
- Use GCS for file storage in production

### Frontend
- Enable production build: `npm run build`
- Use CDN for static assets
- Implement lazy loading for images
- Enable service worker for offline support

---

## Security Best Practices

1. **Never commit `.env` files** to version control
2. **Rotate API keys** regularly
3. **Implement rate limiting** in production
4. **Use HTTPS** in production
5. **Validate file uploads** (size, type, content)
6. **Implement authentication** for production
7. **Use environment-specific configs**

---

## Monitoring & Logging

### View Logs

**Development:**
```bash
# Backend logs in terminal
# Frontend logs in browser console

# Backend log file
tail -f backend/logs/app.log
```

**Docker:**
```bash
docker-compose logs -f backend
docker-compose logs -f frontend
```

**Production:**
- Use cloud logging (Cloud Logging, CloudWatch, etc.)
- Set up error tracking (Sentry, Rollbar, etc.)
- Monitor API usage and quotas

---

## Next Steps

1. ✅ Complete setup following this guide
2. 📖 Read [ARCHITECTURE.md](./ARCHITECTURE.md) for system overview
3. 📚 Review [API.md](./API.md) for API documentation
4. 🧪 Run tests to verify installation
5. 🎨 Customize templates and themes
6. 🚀 Deploy to production

---

## Support & Resources

- **Documentation:** See `/docs` folder
- **API Docs:** http://localhost:8000/docs
- **Issues:** GitHub Issues
- **Gemini API:** https://ai.google.dev/docs

---

**Built with ❤️ using Google Antigravity and Gemini AI**
