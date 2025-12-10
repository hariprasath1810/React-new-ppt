# 📝 Updated Configuration Guide

## ✅ What You Need (Required)

### 1. **Gemini API Key** (REQUIRED)
- Get your free API key from: https://makersuite.google.com/app/apikey
- Add to `backend/.env`:
  ```
  GEMINI_API_KEY=your_actual_api_key_here
  ```

### 2. **LibreOffice** (REQUIRED for PPT conversion)
- **Windows:** https://www.libreoffice.org/download/
- **macOS:** `brew install libreoffice`
- **Linux:** `sudo apt-get install libreoffice`

## ❌ What You DON'T Need (Optional)

### Google Cloud Storage (GCS)
- **NOT REQUIRED** - The app uses **local file storage** by default
- Files are stored in `backend/uploads/` and `backend/temp/`
- Only needed if you want cloud storage for production deployment
- **Leave commented out** in `.env` file

### Redis
- **NOT REQUIRED** - The app uses **in-memory job management** by default
- Only needed for advanced job queue features in production
- **Leave commented out** in `.env` file

## 📝 Minimal .env Configuration

Your `backend/.env` file only needs:

```bash
# REQUIRED: Your Gemini API Key
GEMINI_API_KEY=your_gemini_api_key_here

# Everything else uses sensible defaults!
# The app will work perfectly with just the API key.
```

## 🎯 Full .env Example (with all options)

```bash
# Environment Configuration
ENVIRONMENT=development

# ✅ REQUIRED: Gemini API
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL_VISION=gemini-2.0-flash-exp
GEMINI_MODEL_TEXT=gemini-2.0-flash-exp

# ❌ OPTIONAL: Google Cloud Storage (Leave commented for local storage)
# GCS_BUCKET_NAME=slideflow-storage
# GCS_PROJECT_ID=your-project-id
# GCS_CREDENTIALS_PATH=./credentials.json

# Server Configuration
HOST=0.0.0.0
PORT=8000
WORKERS=4
RELOAD=true

# CORS
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

# File Upload (uses local storage)
MAX_FILE_SIZE=104857600  # 100MB
ALLOWED_EXTENSIONS=ppt,pptx
UPLOAD_DIR=./uploads
TEMP_DIR=./temp

# Processing
MAX_SLIDES=200
PROCESSING_TIMEOUT=300
PARALLEL_AGENTS=true

# ❌ OPTIONAL: Redis (Leave commented for in-memory job management)
# REDIS_HOST=localhost
# REDIS_PORT=6379
# REDIS_DB=0

# Logging
LOG_LEVEL=INFO
LOG_FILE=./logs/app.log

# Rate Limiting
RATE_LIMIT_PER_MINUTE=10
```

## 🚀 Quick Start (Simplified)

1. **Get Gemini API Key:** https://makersuite.google.com/app/apikey
2. **Create `.env` file:**
   ```bash
   cd backend
   copy .env.example .env  # Windows
   # cp .env.example .env  # macOS/Linux
   ```
3. **Edit `.env` and add your API key:**
   ```bash
   GEMINI_API_KEY=your_actual_key_here
   ```
4. **Install LibreOffice** (if not already installed)
5. **Run the app!**

## 📂 Where Files Are Stored

### Local Storage (Default)
- **Uploaded files:** `backend/uploads/`
- **Converted images:** `backend/temp/jobs/{job_id}/images/`
- **Job data:** `backend/temp/jobs/{job_id}.json`
- **Logs:** `backend/logs/app.log`

All files are stored locally on your computer. No cloud services required!

## 🔧 Advanced: Using Cloud Storage (Optional)

If you want to use Google Cloud Storage for production:

1. Create a GCS bucket
2. Download service account credentials
3. Uncomment GCS settings in `.env`:
   ```bash
   GCS_BUCKET_NAME=your-bucket-name
   GCS_PROJECT_ID=your-project-id
   GCS_CREDENTIALS_PATH=./credentials.json
   ```
4. Place credentials file in backend directory

## 🔧 Advanced: Using Redis (Optional)

If you want to use Redis for job queue:

1. Install Redis: https://redis.io/download
2. Start Redis server
3. Uncomment Redis settings in `.env`:
   ```bash
   REDIS_HOST=localhost
   REDIS_PORT=6379
   REDIS_DB=0
   ```

## ✅ Summary

**To run SlideFlow AI, you only need:**
1. ✅ Gemini API Key (free from Google)
2. ✅ LibreOffice (free, open-source)
3. ✅ Python 3.10+ (free)
4. ✅ Node.js 18+ (free)

**You do NOT need:**
- ❌ Google Cloud account
- ❌ GCS bucket
- ❌ Redis server
- ❌ Any paid services

Everything works perfectly with local storage! 🎉
