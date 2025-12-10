# SlideFlow AI – PPT-to-ReactFlow Converter

🚀 **Upload any PowerPoint deck and automatically convert it into a ReactFlow-based interactive slide experience with animations, themes, and editable content powered by multimodal Gemini agents.**

## Overview

SlideFlow AI is an intelligent presentation converter that transforms traditional PowerPoint files into interactive, web-native ReactFlow experiences. Using advanced multimodal AI agents powered by Google Gemini, it extracts content, understands layout, generates animations, and creates beautiful interactive slide decks.

## Key Features

- 📤 **Upload & Conversion**: Upload PPT/PPTX files and convert to images
- 👁️ **Vision-based Understanding**: Extract text, images, charts using Gemini Vision
- 🎨 **Smart Layout Detection**: Auto-detect slide types and apply appropriate templates
- ✨ **Animation Generation**: Create smooth Framer Motion animations
- 🎭 **Theme Extraction**: Automatic color palette and typography detection
- 🔄 **ReactFlow Integration**: Convert slides into interactive node-based diagrams
- ✏️ **Natural Language Editing**: Edit slides using conversational commands
- 📦 **Export Options**: Download as JSON or deployable React app

## Architecture

### Multi-Agent System

1. **Conversion Agent**: PPT → Images (LibreOffice)
2. **OCR + Vision Agent**: Extract content and bounding boxes (Gemini Vision)
3. **Content Structuring Agent**: Convert to Markdown + semantic roles
4. **Template & Layout Agent**: Choose templates and compute positions
5. **Animation Agent**: Generate motion timelines
6. **Theme Agent**: Extract color palettes and typography
7. **ReactFlow Builder Agent**: Create nodes and edges
8. **QA & Validation Agent**: Schema validation and correctness checks
9. **Editor Interaction Agent**: Natural language editing
10. **Master Orchestrator**: Coordinate all agents

### Tech Stack

**Frontend:**
- React + Vite
- ReactFlow
- Framer Motion
- shadcn/ui
- TailwindCSS
- Zustand (state management)

**Backend:**
- FastAPI (Python)
- Google Gemini API (Vision + Text)
- LibreOffice (headless conversion)
- Google Cloud Storage
- Pydantic (schema validation)

## Quick Start

### Prerequisites

- Node.js 18+ and npm
- Python 3.10+
- LibreOffice (for PPT conversion)
- Google AI Studio API Key

### Installation

1. **Clone the repository**
```bash
cd slideflow-ai
```

2. **Backend Setup**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. **Configure Environment**
Create `.env` file in backend directory:
```env
GEMINI_API_KEY=your_gemini_api_key_here
GCS_BUCKET_NAME=your_bucket_name
GCS_PROJECT_ID=your_project_id
ENVIRONMENT=development
```

4. **Frontend Setup**
```bash
cd ../frontend
npm install
```

### Running the Application

1. **Start Backend**
```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

2. **Start Frontend**
```bash
cd frontend
npm run dev
```

3. **Access the Application**
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Usage

### Basic Workflow

1. **Upload PPT**: Drag and drop or select a PowerPoint file
2. **Processing**: Watch as AI agents analyze and convert your slides
3. **Interactive View**: Explore your slides as an interactive ReactFlow diagram
4. **Edit**: Use natural language to modify slides ("Make title bigger", "Change theme to dark")
5. **Export**: Download as JSON or deployable React application

### API Endpoints

- `POST /api/upload` - Upload PowerPoint file
- `GET /api/jobs/{job_id}` - Check processing status
- `GET /api/slides/{slide_id}/analyze` - Get slide analysis
- `POST /api/generate-reactflow` - Generate ReactFlow JSON
- `POST /api/edit` - Apply natural language edits
- `GET /api/export/{job_id}` - Export as React app

## Project Structure

```
slideflow-ai/
├── backend/
│   ├── app/
│   │   ├── agents/          # Multi-agent system
│   │   ├── api/             # FastAPI routes
│   │   ├── core/            # Configuration
│   │   ├── models/          # Pydantic schemas
│   │   ├── services/        # Business logic
│   │   └── utils/           # Utilities
│   ├── tests/
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── lib/             # Utilities
│   │   ├── stores/          # State management
│   │   ├── types/           # TypeScript types
│   │   └── App.tsx
│   ├── package.json
│   └── vite.config.ts
├── shared/
│   └── schemas/             # Shared type definitions
└── README.md
```

## Configuration

### Gemini Models

The application uses:
- **Gemini 2.0 Flash**: Fast processing for OCR and content extraction
- **Gemini 2.0 Pro Vision**: Advanced vision understanding for complex layouts

### Template System

8+ built-in slide templates:
- Title Slide
- Section Header
- Two-Column Layout
- Image-Heavy
- Chart/Data
- Bullet Points
- Quote
- Full Image

## Development

### Running Tests

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

### Building for Production

```bash
# Backend
cd backend
docker build -t slideflow-backend .

# Frontend
cd frontend
npm run build
```

## Deployment

### Docker Compose

```bash
docker-compose up -d
```

### Cloud Deployment

See `deployment/` directory for:
- Google Cloud Run configuration
- Kubernetes manifests
- Terraform scripts

## Performance

- Handles decks up to 200 slides
- ~20 second processing time for typical 30-slide deck
- Parallel agent processing for speed
- Caching for repeated operations

## Limitations

- Maximum file size: 100MB
- Supported formats: PPT, PPTX
- Complex animations may be simplified
- Custom fonts fallback to web-safe alternatives

## Contributing

Contributions welcome! Please read CONTRIBUTING.md for guidelines.

## License

MIT License - see LICENSE file for details.

## Support

- Documentation: [docs.slideflow.ai](https://docs.slideflow.ai)
- Issues: GitHub Issues
- Email: support@slideflow.ai

## Acknowledgments

- Google Gemini for multimodal AI capabilities
- ReactFlow for interactive diagrams
- Framer Motion for animations
- shadcn/ui for beautiful components

---

Built with ❤️ using Google Antigravity and Gemini AI
