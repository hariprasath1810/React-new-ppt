# 🚀 SlideFlow AI - Quick Reference Card

## ✅ What You Need

| Requirement | Cost | Where to Get |
|------------|------|--------------|
| **Gemini API Key** | FREE | https://makersuite.google.com/app/apikey |
| **LibreOffice** | FREE | https://www.libreoffice.org/download/ |
| **Python 3.10+** | FREE | https://www.python.org/downloads/ |
| **Node.js 18+** | FREE | https://nodejs.org/ |

## ❌ What You DON'T Need

- ❌ Google Cloud Storage (GCS)
- ❌ Redis Server
- ❌ Google Cloud Account
- ❌ Any paid services

## 📝 Minimal Setup (3 Steps)

### 1. Get API Key
```
Visit: https://makersuite.google.com/app/apikey
Copy your API key
```

### 2. Configure
```bash
cd backend
copy .env.example .env
# Edit .env and add: GEMINI_API_KEY=your_key_here
```

### 3. Install & Run
```bash
# Run the setup script
setup.bat  # Windows
# OR
./setup.sh  # macOS/Linux

# Then start the app
start-all.bat  # Windows
# OR
./start-all.sh  # macOS/Linux
```

## 🌐 Access Points

| Service | URL |
|---------|-----|
| **Frontend** | http://localhost:5173 |
| **Backend API** | http://localhost:8000 |
| **API Docs** | http://localhost:8000/docs |

## 📂 File Storage (Local)

```
backend/
├── uploads/     ← Uploaded PPT files
├── temp/        ← Processing files
└── logs/        ← Application logs
```

## 🐳 Docker Quick Start

```bash
# 1. Create .env file
echo "GEMINI_API_KEY=your_key_here" > .env

# 2. Start services
docker-compose up -d

# 3. Access at http://localhost
```

## 🔧 Common Commands

### Development
```bash
# Backend
cd backend
venv\Scripts\activate
uvicorn app.main:app --reload

# Frontend
cd frontend
npm run dev
```

### Testing
```bash
cd backend
pytest
```

### Docker
```bash
docker-compose up -d      # Start
docker-compose logs -f    # View logs
docker-compose down       # Stop
```

## 📚 Documentation

| File | Purpose |
|------|---------|
| `README.md` | Project overview |
| `SETUP.md` | Complete setup guide |
| `QUICKSTART.md` | Quick start |
| `CONFIGURATION.md` | Configuration details |
| `NO_CLOUD_DEPENDENCIES.md` | GCS/Redis removal info |
| `API.md` | API documentation |
| `ARCHITECTURE.md` | System architecture |

## 🆘 Troubleshooting

### LibreOffice not found
```bash
# Windows: Add to PATH
C:\Program Files\LibreOffice\program

# macOS
brew install libreoffice

# Linux
sudo apt-get install libreoffice
```

### Port already in use
```bash
# Change port in backend/.env
PORT=8001
```

### API Key error
```
Verify GEMINI_API_KEY in backend/.env
Check quota at https://makersuite.google.com/
```

## 📊 Features

- ✅ PPT/PPTX upload
- ✅ AI-powered content extraction
- ✅ Smart template selection
- ✅ Animation generation
- ✅ Theme extraction
- ✅ Interactive ReactFlow visualization
- ✅ Real-time processing status
- ✅ JSON export
- ✅ Natural language editing

## 🎯 Typical Workflow

1. Open http://localhost:5173
2. Drag & drop PPT file
3. Wait 20-60 seconds
4. Explore interactive ReactFlow
5. Export as JSON

## 💡 Pro Tips

- Use `PARALLEL_AGENTS=true` for faster processing
- Set `MAX_SLIDES=50` for quicker testing
- Check `backend/logs/app.log` for debugging
- Use API docs at `/docs` for testing

## 🔗 Quick Links

- **Gemini API**: https://makersuite.google.com/app/apikey
- **LibreOffice**: https://www.libreoffice.org/download/
- **Python**: https://www.python.org/downloads/
- **Node.js**: https://nodejs.org/
- **ReactFlow**: https://reactflow.dev/
- **FastAPI**: https://fastapi.tiangolo.com/

---

**Need help?** Check the documentation files or open an issue!

**Ready to convert?** Just add your Gemini API key and run! 🚀
