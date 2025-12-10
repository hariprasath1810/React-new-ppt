# API Documentation

## Base URL
```
Development: http://localhost:8000
Production: https://your-domain.com
```

## Authentication
Currently no authentication required. For production, implement API keys or OAuth.

## Endpoints

### 1. Upload Presentation

**POST** `/api/upload`

Upload a PowerPoint file for conversion.

**Request:**
- Content-Type: `multipart/form-data`
- Body: Form data with `file` field

**Response:**
```json
{
  "job_id": "uuid-string",
  "filename": "presentation.pptx",
  "slide_count": 0,
  "slides": [],
  "message": "Upload successful. Processing started."
}
```

**Status Codes:**
- 200: Success
- 400: Invalid file type or size
- 500: Server error

**Example:**
```bash
curl -X POST http://localhost:8000/api/upload \
  -F "file=@presentation.pptx"
```

---

### 2. Get Job Status

**GET** `/api/jobs/{job_id}`

Get the current status of a processing job.

**Parameters:**
- `job_id` (path): Job identifier

**Response:**
```json
{
  "job_id": "uuid-string",
  "status": "processing|completed|failed",
  "progress": 0.75,
  "slides_processed": 15,
  "total_slides": 20,
  "reactflow_output": {
    "nodes": [...],
    "edges": [...],
    "metadata": {...}
  },
  "error": null
}
```

**Status Values:**
- `pending`: Job created, not started
- `processing`: Currently processing
- `completed`: Successfully completed
- `failed`: Processing failed

**Example:**
```bash
curl http://localhost:8000/api/jobs/abc-123-def
```

---

### 3. Get Slide Image

**GET** `/api/jobs/{job_id}/slides/{slide_index}/image`

Get the full-size image for a specific slide.

**Parameters:**
- `job_id` (path): Job identifier
- `slide_index` (path): Slide index (0-based)

**Response:**
- Content-Type: `image/jpeg`
- Binary image data

**Example:**
```bash
curl http://localhost:8000/api/jobs/abc-123/slides/0/image \
  --output slide_0.jpg
```

---

### 4. Get Slide Thumbnail

**GET** `/api/jobs/{job_id}/slides/{slide_index}/thumbnail`

Get the thumbnail image for a specific slide.

**Parameters:**
- `job_id` (path): Job identifier
- `slide_index` (path): Slide index (0-based)

**Response:**
- Content-Type: `image/jpeg`
- Binary thumbnail image data

---

### 5. Edit Slide

**POST** `/api/edit`

Edit a slide using natural language instructions.

**Request:**
```json
{
  "job_id": "uuid-string",
  "slide_id": "slide_0",
  "instruction": "Make the title bigger and change color to blue"
}
```

**Response:**
```json
{
  "success": true,
  "slide_id": "slide_0",
  "updated_data": {
    "element_layouts": [...],
    "theme": {...}
  },
  "message": "Title font size increased and color changed to blue"
}
```

**Example Instructions:**
- "Make slide 3 title bigger"
- "Change template to two-column"
- "Remove image from slide 4"
- "Change color scheme to dark mode"
- "Add fade-in animation to bullets"

---

### 6. Export Project

**POST** `/api/export`

Export the ReactFlow project as JSON or React app.

**Request:**
```json
{
  "job_id": "uuid-string",
  "format": "json",
  "include_assets": true
}
```

**Parameters:**
- `format`: "json" or "react-app"
- `include_assets`: Include images and assets

**Response:**
```json
{
  "download_url": "/api/jobs/abc-123/download/reactflow.json",
  "format": "json",
  "size_bytes": 1048576,
  "expires_at": "2024-01-02T00:00:00Z"
}
```

---

### 7. Download Export

**GET** `/api/jobs/{job_id}/download/{filename}`

Download an exported file.

**Parameters:**
- `job_id` (path): Job identifier
- `filename` (path): File to download

**Response:**
- Binary file data

---

### 8. Health Check

**GET** `/api/health`

Check if the API is running.

**Response:**
```json
{
  "status": "healthy",
  "service": "SlideFlow AI"
}
```

---

## Data Models

### SlideImage
```typescript
{
  id: string;
  index: number;
  image_url: string;
  thumbnail_url?: string;
  width: number;
  height: number;
}
```

### ReactFlowNode
```typescript
{
  id: string;
  type: "slideNode";
  position: { x: number; y: number };
  data: {
    slide_id: string;
    index: number;
    template_id: string;
    markdown: string;
    image_url: string;
    thumbnail_url: string;
    theme: Theme;
    animations: Animation[];
    // ... more fields
  };
}
```

### ReactFlowEdge
```typescript
{
  id: string;
  source: string;
  target: string;
  type: "smoothstep";
  animated: boolean;
  label?: string;
}
```

---

## Error Handling

All errors follow this format:

```json
{
  "detail": "Error message describing what went wrong"
}
```

**Common Error Codes:**
- 400: Bad Request (invalid input)
- 404: Not Found (job/resource doesn't exist)
- 413: Payload Too Large (file too big)
- 422: Validation Error (invalid data format)
- 500: Internal Server Error

---

## Rate Limiting

Default: 10 requests per minute per IP

**Headers:**
- `X-RateLimit-Limit`: Maximum requests allowed
- `X-RateLimit-Remaining`: Requests remaining
- `X-RateLimit-Reset`: Time when limit resets

**Response when limited:**
```json
{
  "detail": "Rate limit exceeded. Try again in 60 seconds."
}
```

---

## WebSocket Support (Future)

Real-time job progress updates via WebSocket:

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/jobs/{job_id}');

ws.onmessage = (event) => {
  const update = JSON.parse(event.data);
  console.log('Progress:', update.progress);
};
```

---

## Interactive Documentation

Visit http://localhost:8000/docs for interactive Swagger UI documentation where you can test all endpoints directly in your browser.
