# SlideFlow AI - Architecture Overview

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         Frontend                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  Upload  │  │ ReactFlow│  │  Framer  │  │  Editor  │   │
│  │   Zone   │  │  Viewer  │  │  Motion  │  │   Panel  │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
│                    React + Vite + TailwindCSS               │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼ HTTP/REST
┌─────────────────────────────────────────────────────────────┐
│                      Backend (FastAPI)                       │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              API Routes & Controllers                 │  │
│  └──────────────────────────────────────────────────────┘  │
│                              │                               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │           Master Orchestrator                         │  │
│  │  • Job Management                                     │  │
│  │  • Agent Coordination                                 │  │
│  │  • Error Handling                                     │  │
│  └──────────────────────────────────────────────────────┘  │
│                              │                               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              Multi-Agent System                       │  │
│  │                                                        │  │
│  │  Agent 1: Conversion (LibreOffice)                    │  │
│  │  Agent 2: OCR + Vision (Gemini Vision)               │  │
│  │  Agent 3: Content Structuring (Gemini)               │  │
│  │  Agent 4: Template & Layout (Gemini)                 │  │
│  │  Agent 5: Animation (Gemini)                         │  │
│  │  Agent 6: Theme Extraction (Gemini Vision)           │  │
│  │  Agent 7: ReactFlow Builder (Gemini)                 │  │
│  │  Agent 8: QA & Validation (Gemini)                   │  │
│  │  Agent 9: Editor Interaction (Gemini)                │  │
│  │                                                        │  │
│  └──────────────────────────────────────────────────────┘  │
│                              │                               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              Services Layer                           │  │
│  │  • Gemini Client                                      │  │
│  │  • Job Manager                                        │  │
│  │  • File Storage                                       │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    External Services                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  Gemini  │  │   GCS    │  │  Redis   │  │LibreOffice│  │
│  │   API    │  │ Storage  │  │  Queue   │  │ Headless │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Data Flow

### 1. Upload Phase
```
User → Upload PPT → FastAPI → Save to Disk → Create Job → Return Job ID
```

### 2. Conversion Phase
```
Background Task → Agent 1 (Conversion) → LibreOffice → PDF → Images
                                                              ↓
                                                    Save to GCS/Disk
                                                              ↓
                                                    Update Job with Slide Images
```

### 3. Processing Phase (Per Slide)
```
For each slide:
  ├─ Agent 2 (OCR Vision) → Gemini Vision → Extract Blocks
  │                                              ↓
  ├─ Agent 3 (Content) → Gemini → Markdown + Structure
  │                                              ↓
  ├─ Agent 4 (Layout) → Gemini → Template + Positions
  │                                              ↓
  ├─ Agent 5 (Animation) → Gemini → Animations
  │                                              ↓
  └─ Agent 8 (QA) → Gemini → Validation
                                              ↓
                                    Store Processed Slide
```

### 4. Theme Extraction
```
Agent 6 (Theme) → Analyze First 5 Slides → Gemini Vision → Color Palette + Typography
```

### 5. ReactFlow Generation
```
Agent 7 (ReactFlow Builder) → All Processed Slides + Theme → Gemini → Nodes + Edges
                                                                          ↓
                                                                Save to Job
                                                                          ↓
                                                            Return to Frontend
```

### 6. Rendering Phase
```
Frontend → Fetch ReactFlow Data → ReactFlow Library → Render Interactive Diagram
                                                              ↓
                                                    SlideNode Components
                                                              ↓
                                                    Framer Motion Animations
```

## Agent Details

### Agent 1: Conversion Agent
- **Technology:** LibreOffice Headless
- **Input:** PPT/PPTX file
- **Output:** JPG images (one per slide)
- **Process:** PPT → PDF → Images
- **No AI:** Pure deterministic conversion

### Agent 2: OCR + Vision Agent
- **Model:** Gemini 2.0 Flash (Vision)
- **Input:** Slide image
- **Output:** Content blocks with bounding boxes
- **Tasks:**
  - Text extraction (OCR)
  - Image detection
  - Chart/table identification
  - Layout understanding

### Agent 3: Content Structuring Agent
- **Model:** Gemini 2.0 Flash
- **Input:** OCR blocks
- **Output:** Markdown + semantic structure
- **Tasks:**
  - Slide type classification
  - Semantic role assignment
  - Markdown conversion
  - Hierarchy detection

### Agent 4: Template & Layout Agent
- **Model:** Gemini 2.0 Flash
- **Input:** Content structure + OCR data
- **Output:** Template ID + element positions
- **Tasks:**
  - Template selection
  - Layout optimization
  - Position calculation
  - Responsive design

### Agent 5: Animation Agent
- **Model:** Gemini 2.0 Flash
- **Input:** Content + layout
- **Output:** Animation timeline
- **Tasks:**
  - Animation type selection
  - Timing calculation
  - Stagger effects
  - Camera transitions

### Agent 6: Theme Agent
- **Model:** Gemini 2.0 Flash (Vision)
- **Input:** Multiple slide images
- **Output:** Color palette + typography
- **Tasks:**
  - Color extraction
  - Palette generation
  - Font detection
  - Contrast validation

### Agent 7: ReactFlow Builder Agent
- **Model:** Gemini 2.0 Flash
- **Input:** All processed slides + theme
- **Output:** ReactFlow nodes + edges
- **Tasks:**
  - Node creation
  - Edge generation
  - Auto-layout
  - Metadata compilation

### Agent 8: QA & Validation Agent
- **Model:** Gemini 2.0 Flash
- **Input:** All agent outputs
- **Output:** Validation report
- **Tasks:**
  - Schema validation
  - Quality scoring
  - Issue detection
  - Suggestions

### Agent 9: Editor Interaction Agent
- **Model:** Gemini 2.0 Flash
- **Input:** Natural language instruction + current data
- **Output:** Updated slide data
- **Tasks:**
  - Instruction parsing
  - Data modification
  - Consistency maintenance

## Technology Stack

### Backend
- **Framework:** FastAPI
- **Language:** Python 3.10+
- **AI:** Google Gemini API
- **Validation:** Pydantic
- **Async:** asyncio
- **Logging:** Loguru
- **Conversion:** LibreOffice, pdf2image

### Frontend
- **Framework:** React 18
- **Build Tool:** Vite
- **Language:** TypeScript
- **Styling:** TailwindCSS
- **Diagrams:** ReactFlow
- **Animations:** Framer Motion
- **UI Components:** shadcn/ui
- **State:** Zustand
- **HTTP:** Axios

### Infrastructure
- **Containerization:** Docker
- **Orchestration:** Docker Compose
- **Storage:** Google Cloud Storage (optional)
- **Queue:** Redis (optional)
- **Web Server:** Nginx (production)

## Performance Considerations

### Parallel Processing
- Slides processed in parallel when `PARALLEL_AGENTS=true`
- Reduces total processing time by ~60%
- Configurable based on API rate limits

### Caching
- Job data cached in memory + disk
- Gemini responses can be cached
- Image thumbnails generated once

### Rate Limiting
- Configurable per-minute limits
- Graceful degradation on quota exceeded
- Retry logic with exponential backoff

### Optimization
- Lazy loading of slide images
- Progressive rendering
- Thumbnail generation
- Compressed image storage

## Security

### API Keys
- Environment variables only
- Never committed to version control
- Rotation support

### File Upload
- Size limits enforced
- Extension validation
- Virus scanning (recommended)
- Isolated storage

### CORS
- Configurable origins
- Credentials support
- Preflight caching

## Scalability

### Horizontal Scaling
- Stateless backend design
- Shared Redis for job queue
- GCS for file storage
- Load balancer ready

### Vertical Scaling
- Configurable worker count
- Memory-efficient processing
- Streaming for large files

---

For implementation details, see individual module documentation in `/backend/app/`.
