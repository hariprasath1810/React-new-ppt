"""
Main FastAPI application for SlideFlow AI backend.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.api.routes import router
from app.core.config import settings
from app.core.logger import app_logger as logger


# Create FastAPI app
app = FastAPI(
    title="SlideFlow AI",
    description="Convert PowerPoint presentations into interactive ReactFlow experiences using multimodal AI agents",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router)

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    logger.info("=" * 80)
    logger.info("SlideFlow AI Backend Starting...")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"Gemini Model (Vision): {settings.GEMINI_MODEL_VISION}")
    logger.info(f"Gemini Model (Text): {settings.GEMINI_MODEL_TEXT}")
    logger.info(f"Max File Size: {settings.MAX_FILE_SIZE / 1024 / 1024}MB")
    logger.info(f"Max Slides: {settings.MAX_SLIDES}")
    logger.info(f"Parallel Agents: {settings.PARALLEL_AGENTS}")
    logger.info("=" * 80)


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("SlideFlow AI Backend Shutting Down...")


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "service": "SlideFlow AI",
        "version": "1.0.0",
        "description": "PPT to ReactFlow Converter powered by Gemini AI",
        "docs": "/docs",
        "health": "/api/health"
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.RELOAD,
        log_level=settings.LOG_LEVEL.lower()
    )
