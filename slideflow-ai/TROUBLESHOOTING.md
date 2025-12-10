# 🔧 Troubleshooting: Empty Slide Nodes Issue

## 🐛 Problem Description

You're seeing empty placeholder nodes in the ReactFlow diagram instead of actual slide content. The nodes show as gray rectangles with slide numbers but no images or text content.

## 🔍 Root Cause

The backend is likely **not processing the slides with AI agents**. This can happen for several reasons:

1. **LibreOffice not installed** - Can't convert PPT to images
2. **Gemini API issues** - API key invalid or quota exceeded  
3. **Processing timeout** - Large files taking too long
4. **Silent errors** - Backend failing without proper error messages

## ✅ Step-by-Step Fix

### Step 1: Check Browser Console

1. Open browser DevTools (Press `F12`)
2. Go to **Console** tab
3. Upload a PPT file
4. Look for console logs showing:
   ```
   Uploading file: presentation.pptx 12345678
   Upload response: {job_id: "...", ...}
   Initial job status: {status: "processing", ...}
   Polling job status: {...}
   ```

**What to look for:**
- ❌ If you see errors about "Cannot read properties of undefined (reading 'payload')" - this means the API response structure is wrong
- ❌ If `reactflow_output` is null or undefined - processing failed
- ✅ If you see proper data with `nodes` and `edges` - frontend is working

### Step 2: Check Backend Logs

Look at the terminal running the backend server. You should see:

**Good signs:**
```
INFO: POST /api/upload
INFO: Starting background processing for job_id
INFO: Converting PPT to images...
INFO: Processing slide 1/10
INFO: OCR Vision Agent processing...
INFO: Content Structuring Agent processing...
INFO: Building ReactFlow graph...
INFO: Job completed successfully
```

**Bad signs:**
```
ERROR: LibreOffice not found
ERROR: Gemini API error: Invalid API key
ERROR: Timeout processing slide
WARNING: Using fallback layout
```

### Step 3: Verify LibreOffice Installation

**Windows:**
```bash
# Check if LibreOffice is installed
soffice --version

# Should output something like:
# LibreOffice 7.x.x.x
```

**If not installed:**
1. Download: https://www.libreoffice.org/download/
2. Install to default location: `C:\Program Files\LibreOffice`
3. Add to PATH: `C:\Program Files\LibreOffice\program`
4. Restart terminal and backend server

### Step 4: Verify Gemini API Key

1. Check `backend/.env` file:
   ```bash
   GEMINI_API_KEY=your_actual_key_here
   ```

2. Test the API key:
   - Visit: https://makersuite.google.com/
   - Check if your key is active
   - Verify quota hasn't been exceeded

3. If key is wrong:
   - Get a new key from https://makersuite.google.com/app/apikey
   - Update `backend/.env`
   - Restart backend server

### Step 5: Test with Small File

1. Create a simple 2-3 slide PowerPoint
2. Upload it to test
3. Check if it processes correctly
4. If it works, the issue is with large files

### Step 6: Check Backend API Directly

**Test the health endpoint:**
```bash
curl http://localhost:8000/api/health
```

**Should return:**
```json
{"status": "healthy", "service": "SlideFlow AI"}
```

**Test upload directly:**
```bash
curl -X POST http://localhost:8000/api/upload \
  -F "file=@path/to/test.pptx"
```

**Should return job_id and slide info**

### Step 7: Enable Debug Logging

Edit `backend/.env`:
```bash
LOG_LEVEL=DEBUG
```

Restart backend server. You'll see much more detailed logs.

## 🔧 Common Fixes

### Fix 1: LibreOffice Not Found

**Error:** `LibreOffice executable not found`

**Solution:**
```bash
# Windows - Add to PATH
setx PATH "%PATH%;C:\Program Files\LibreOffice\program"

# Or edit backend/app/services/conversion.py
# Update the LibreOffice path manually
```

### Fix 2: Gemini API Key Invalid

**Error:** `Invalid API key` or `403 Forbidden`

**Solution:**
1. Get new API key: https://makersuite.google.com/app/apikey
2. Update `backend/.env`:
   ```bash
   GEMINI_API_KEY=your_new_key_here
   ```
3. Restart backend

### Fix 3: Processing Timeout

**Error:** `Processing timeout exceeded`

**Solution:**
Edit `backend/.env`:
```bash
PROCESSING_TIMEOUT=600  # Increase to 10 minutes
MAX_SLIDES=50  # Reduce max slides
```

### Fix 4: Memory Issues

**Error:** `Out of memory` or slow processing

**Solution:**
```bash
# Disable parallel processing
PARALLEL_AGENTS=false

# Reduce max file size
MAX_FILE_SIZE=524288000  # 500MB instead of 1GB
```

### Fix 5: Frontend Not Receiving Data

**Error:** Empty nodes or "Cannot read properties"

**Solution:**
The backend is returning data but frontend can't parse it.

Check browser console for the actual response:
```javascript
console.log('Job status:', status);
console.log('ReactFlow output:', status.reactflow_output);
```

If `reactflow_output` is null, the backend processing failed.

## 🧪 Manual Testing Steps

### Test 1: Backend Only

```bash
# 1. Upload a file
curl -X POST http://localhost:8000/api/upload \
  -F "file=@test.pptx"

# Note the job_id from response

# 2. Check job status
curl http://localhost:8000/api/jobs/{job_id}

# 3. Wait and check again
# Should eventually show status: "completed"
# And have reactflow_output with nodes and edges
```

### Test 2: Check Slide Images

After upload, check if images were created:
```
backend/temp/jobs/{job_id}/images/
```

Should contain:
- `slide_0.jpg`
- `slide_1.jpg`
- etc.

If no images = LibreOffice conversion failed

### Test 3: Check Job JSON

```
backend/temp/jobs/{job_id}.json
```

Should contain full job data with processed slides.

## 📊 Expected vs Actual

### Expected Behavior:
1. Upload PPT → Backend converts to images
2. AI agents process each slide
3. ReactFlow graph generated with content
4. Frontend displays interactive diagram with slide previews

### Actual Behavior (Your Issue):
1. Upload PPT → ✅ Works
2. Processing → ❓ Unknown (check logs)
3. ReactFlow graph → ⚠️ Empty nodes
4. Frontend → ❌ Shows placeholders only

## 🎯 Quick Diagnostic

Run this in browser console after upload:

```javascript
// Check what data we're getting
const jobId = 'your-job-id-here';
fetch(`http://localhost:8000/api/jobs/${jobId}`)
  .then(r => r.json())
  .then(data => {
    console.log('Full job data:', data);
    console.log('Status:', data.status);
    console.log('ReactFlow output:', data.reactflow_output);
    console.log('Nodes:', data.reactflow_output?.nodes);
    console.log('First node data:', data.reactflow_output?.nodes[0]?.data);
  });
```

**What to check:**
- If `reactflow_output` is null → Processing failed
- If `nodes` array is empty → No slides processed
- If node `data` is missing fields → AI agents didn't run

## 🚀 Next Steps

1. ✅ **Added console logging** to frontend (already done)
2. ⏭️ **Upload a test file** and check browser console
3. ⏭️ **Check backend terminal** for error messages
4. ⏭️ **Verify LibreOffice** is installed
5. ⏭️ **Verify Gemini API key** is valid
6. ⏭️ **Try a small 2-3 slide PPT** first

## 📞 Getting Help

If still not working, provide:
1. Browser console logs (full output)
2. Backend terminal logs (last 50 lines)
3. `backend/.env` file (hide API key)
4. PPT file size and slide count
5. LibreOffice version: `soffice --version`

---

**Most likely issue:** LibreOffice not installed or Gemini API key not working.

**Quick test:** Check backend logs when you upload - you should see "Converting PPT to images" message.
