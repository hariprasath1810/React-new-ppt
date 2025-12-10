"""
Pydantic models for SlideFlow AI data structures.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Literal
from datetime import datetime


# ============================================================================
# Base Models
# ============================================================================

class BoundingBox(BaseModel):
    """Bounding box coordinates."""
    x: float = Field(..., description="X coordinate (0-1 normalized)")
    y: float = Field(..., description="Y coordinate (0-1 normalized)")
    w: float = Field(..., description="Width (0-1 normalized)")
    h: float = Field(..., description="Height (0-1 normalized)")


class ContentBlock(BaseModel):
    """A block of content extracted from a slide."""
    id: str = Field(..., description="Unique block identifier")
    bbox: BoundingBox = Field(..., description="Bounding box")
    type: Literal["text", "image", "table", "chart", "shape"] = Field(..., description="Block type")
    text: Optional[str] = Field(None, description="Extracted text content")
    confidence: float = Field(0.0, ge=0.0, le=1.0, description="OCR confidence score")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


# ============================================================================
# Agent Output Schemas
# ============================================================================

class OCRVisionOutput(BaseModel):
    """Output from OCR + Vision Agent (Agent 2)."""
    slide_id: str
    blocks: List[ContentBlock]
    detected_language: str = "en"
    overall_confidence: float = Field(0.0, ge=0.0, le=1.0)


class StructuredBlock(BaseModel):
    """Structured content block with semantic role."""
    id: str
    role: Literal["title", "subtitle", "heading", "body", "caption", "footer", "bullet", "number"]
    content: str
    level: int = Field(1, ge=1, le=6, description="Heading level for hierarchical content")
    original_block_id: str


class ContentStructureOutput(BaseModel):
    """Output from Content Structuring Agent (Agent 3)."""
    slide_id: str
    type: Literal["title", "section", "two-col", "image-heavy", "chart", "bullets", "quote", "full-image"]
    markdown: str
    structured_blocks: List[StructuredBlock]


class ElementLayout(BaseModel):
    """Layout position for a single element."""
    block_id: str
    x: float = Field(..., ge=0.0, le=1.0)
    y: float = Field(..., ge=0.0, le=1.0)
    w: float = Field(..., ge=0.0, le=1.0)
    h: float = Field(..., ge=0.0, le=1.0)
    z_index: int = Field(0, description="Stacking order")


class TemplateLayoutOutput(BaseModel):
    """Output from Template & Layout Agent (Agent 4)."""
    slide_id: str
    template_id: str
    element_layouts: List[ElementLayout]
    background_color: Optional[str] = None
    background_image: Optional[str] = None


class Animation(BaseModel):
    """Single animation definition."""
    element_id: str
    type: Literal["fadeIn", "fadeOut", "slideIn", "slideOut", "zoomIn", "zoomOut", "bounce", "pulse"]
    duration: float = Field(0.6, gt=0.0, le=5.0, description="Duration in seconds")
    delay: float = Field(0.0, ge=0.0, le=10.0, description="Delay before start in seconds")
    easing: str = Field("easeOut", description="Easing function")


class CameraTransition(BaseModel):
    """Camera/viewport transition between slides."""
    type: Literal["pan", "zoom", "fade", "none"]
    duration: int = Field(800, gt=0, le=5000, description="Duration in milliseconds")
    easing: str = "easeInOut"


class AnimationOutput(BaseModel):
    """Output from Animation Agent (Agent 5)."""
    slide_id: str
    animations: List[Animation]
    camera_transition: CameraTransition


class ThemeOutput(BaseModel):
    """Output from Theme Agent (Agent 6)."""
    theme_id: str
    colors: List[str] = Field(..., min_length=2, description="Color palette (hex codes)")
    primary_color: str
    secondary_color: str
    background_color: str
    text_color: str
    font_family: str = "Inter"
    font_size_base: int = Field(16, gt=0)


class ReactFlowNode(BaseModel):
    """ReactFlow node definition."""
    id: str
    type: str = "slideNode"
    position: Dict[str, float] = Field(..., description="x, y coordinates")
    data: Dict[str, Any] = Field(..., description="Node data including slide content")


class ReactFlowEdge(BaseModel):
    """ReactFlow edge definition."""
    id: str
    source: str
    target: str
    type: str = "smoothstep"
    animated: bool = False
    label: Optional[str] = None


class ReactFlowOutput(BaseModel):
    """Output from ReactFlow Builder Agent (Agent 7)."""
    nodes: List[ReactFlowNode]
    edges: List[ReactFlowEdge]
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ValidationIssue(BaseModel):
    """A validation issue found by QA agent."""
    severity: Literal["error", "warning", "info"]
    slide_id: Optional[str] = None
    agent: str
    message: str
    suggestion: Optional[str] = None


class QAValidationOutput(BaseModel):
    """Output from QA & Validation Agent (Agent 8)."""
    is_valid: bool
    issues: List[ValidationIssue]
    overall_score: float = Field(0.0, ge=0.0, le=1.0, description="Overall quality score")


# ============================================================================
# Slide & Job Models
# ============================================================================

class SlideImage(BaseModel):
    """Slide image metadata."""
    id: str
    index: int
    image_url: str
    thumbnail_url: Optional[str] = None
    width: int
    height: int


class ProcessedSlide(BaseModel):
    """Fully processed slide with all agent outputs."""
    id: str
    index: int
    image: SlideImage
    ocr_vision: Optional[OCRVisionOutput] = None
    content_structure: Optional[ContentStructureOutput] = None
    template_layout: Optional[TemplateLayoutOutput] = None
    animation: Optional[AnimationOutput] = None
    theme: Optional[ThemeOutput] = None
    validation: Optional[QAValidationOutput] = None


class Job(BaseModel):
    """Processing job."""
    id: str
    filename: str
    status: Literal["pending", "processing", "completed", "failed"]
    created_at: datetime
    updated_at: datetime
    slides: List[SlideImage] = Field(default_factory=list)
    processed_slides: List[ProcessedSlide] = Field(default_factory=list)
    reactflow_output: Optional[ReactFlowOutput] = None
    error: Optional[str] = None
    progress: float = Field(0.0, ge=0.0, le=1.0)


# ============================================================================
# API Request/Response Models
# ============================================================================

class UploadResponse(BaseModel):
    """Response from upload endpoint."""
    job_id: str
    filename: str
    slide_count: int
    slides: List[SlideImage]
    message: str = "Upload successful"


class JobStatusResponse(BaseModel):
    """Response from job status endpoint."""
    job_id: str
    status: str
    progress: float
    slides_processed: int
    total_slides: int
    reactflow_output: Optional[ReactFlowOutput] = None
    error: Optional[str] = None


class EditRequest(BaseModel):
    """Request to edit slide using natural language."""
    job_id: str
    slide_id: str
    instruction: str


class EditResponse(BaseModel):
    """Response from edit endpoint."""
    success: bool
    slide_id: str
    updated_data: Dict[str, Any]
    message: str


class ExportRequest(BaseModel):
    """Request to export ReactFlow app."""
    job_id: str
    format: Literal["json", "react-app"] = "json"
    include_assets: bool = True


class ExportResponse(BaseModel):
    """Response from export endpoint."""
    download_url: str
    format: str
    size_bytes: int
    expires_at: datetime
