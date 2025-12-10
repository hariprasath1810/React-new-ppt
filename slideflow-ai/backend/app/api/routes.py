"""
API routes for SlideFlow AI backend.
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from typing import Optional
from pathlib import Path
import shutil
import asyncio

from app.models.schemas import (
    UploadResponse, JobStatusResponse, EditRequest, EditResponse,
    ExportRequest, ExportResponse, SlideImage
)
from app.services.job_manager import job_manager
from app.services.conversion import conversion_agent
from app.services.orchestrator import orchestrator
from app.core.config import settings
from app.core.logger import app_logger as logger
import uuid
from datetime import datetime, timedelta


router = APIRouter(prefix="/api", tags=["slideflow"])


@router.post("/upload", response_model=UploadResponse)
async def upload_presentation(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None
):
    """
    Upload a PowerPoint file for conversion.
    
    Args:
        file: PPT/PPTX file
    
    Returns:
        UploadResponse with job ID and slide information
    """
    logger.info(f"Received upload: {file.filename}")
    
    # Validate file extension
    file_ext = Path(file.filename).suffix.lower().replace('.', '')
    if file_ext not in settings.allowed_extensions_list:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {settings.ALLOWED_EXTENSIONS}"
        )
    
    # Validate file size
    file.file.seek(0, 2)  # Seek to end
    file_size = file.file.tell()
    file.file.seek(0)  # Reset
    
    if file_size > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: {settings.MAX_FILE_SIZE / 1024 / 1024}MB"
        )
    
    # Create job
    job = job_manager.create_job(file.filename)
    job_dir = job_manager.get_job_directory(job.id)
    
    # Save uploaded file
    upload_path = job_dir / f"original.{file_ext}"
    try:
        with open(upload_path, 'wb') as f:
            shutil.copyfileobj(file.file, f)
        logger.info(f"Saved upload to {upload_path}")
    except Exception as e:
        logger.error(f"Error saving upload: {str(e)}")
        raise HTTPException(status_code=500, detail="Error saving file")
    
    # Start background processing
    background_tasks.add_task(process_presentation, job.id, upload_path)
    
    return UploadResponse(
        job_id=job.id,
        filename=file.filename,
        slide_count=0,  # Will be updated during processing
        slides=[],
        message="Upload successful. Processing started."
    )


async def process_presentation(job_id: str, ppt_path: Path):
    """
    Background task to process presentation.
    
    Args:
        job_id: Job identifier
        ppt_path: Path to uploaded PPT file
    """
    logger.info(f"Starting background processing for job {job_id}")
    
    try:
        # Update status
        job_manager.update_job(job_id, status="processing", progress=0.1)
        
        # Step 1: Convert PPT to images
        logger.info("Step 1: Converting PPT to images...")
        job_dir = job_manager.get_job_directory(job_id)
        images_dir = job_dir / "images"
        images_dir.mkdir(exist_ok=True)
        
        image_paths = await conversion_agent.convert_ppt_to_images(
            ppt_path, images_dir, job_id
        )
        
        # Create SlideImage objects
        slide_images = []
        for i, img_path in enumerate(image_paths):
            thumb_path = images_dir / f"slide_{i}_thumb.jpg"
            
            slide_image = SlideImage(
                id=f"slide_{i}",
                index=i,
                image_url=f"/api/jobs/{job_id}/slides/{i}/image",
                thumbnail_url=f"/api/jobs/{job_id}/slides/{i}/thumbnail" if thumb_path.exists() else None,
                width=1920,  # TODO: Get actual dimensions
                height=1080
            )
            slide_images.append(slide_image)
        
        job_manager.update_job(job_id, slides=slide_images, progress=0.3)
        
        # Step 2: Process through agent pipeline
        logger.info("Step 2: Processing through AI agents...")
        job = job_manager.get_job(job_id)
        
        reactflow_output = await orchestrator.process_job(
            job, slide_images, images_dir
        )
        
        # Step 3: Save results
        logger.info("Step 3: Saving results...")
        job_manager.update_job(
            job_id,
            status="completed",
            reactflow_output=reactflow_output,
            progress=1.0
        )
        
        logger.info(f"Job {job_id} completed successfully")
        
    except Exception as e:
        logger.error(f"Error processing job {job_id}: {str(e)}")
        job_manager.update_job(
            job_id,
            status="failed",
            error=str(e)
        )


@router.get("/jobs/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str):
    """
    Get the status of a processing job.
    
    Args:
        job_id: Job identifier
    
    Returns:
        JobStatusResponse with current status
    """
    job = job_manager.get_job(job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return JobStatusResponse(
        job_id=job.id,
        status=job.status,
        progress=job.progress,
        slides_processed=len(job.processed_slides),
        total_slides=len(job.slides),
        reactflow_output=job.reactflow_output,
        error=job.error
    )


@router.get("/jobs/{job_id}/slides/{slide_index}/image")
async def get_slide_image(job_id: str, slide_index: int):
    """Get full-size slide image."""
    job_dir = job_manager.get_job_directory(job_id)
    image_path = job_dir / "images" / f"slide_{slide_index}.jpg"
    
    if not image_path.exists():
        raise HTTPException(status_code=404, detail="Image not found")
    
    return FileResponse(image_path, media_type="image/jpeg")


@router.get("/jobs/{job_id}/slides/{slide_index}/thumbnail")
async def get_slide_thumbnail(job_id: str, slide_index: int):
    """Get slide thumbnail."""
    job_dir = job_manager.get_job_directory(job_id)
    thumb_path = job_dir / "images" / f"slide_{slide_index}_thumb.jpg"
    
    if not thumb_path.exists():
        # Fallback to full image
        return await get_slide_image(job_id, slide_index)
    
    return FileResponse(thumb_path, media_type="image/jpeg")


@router.post("/edit", response_model=EditResponse)
async def edit_slide(request: EditRequest):
    """
    Edit a slide using natural language.
    
    Args:
        request: Edit request with instruction
    
    Returns:
        EditResponse with updated data
    """
    job = job_manager.get_job(request.job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Find the slide
    slide_data = None
    if job.reactflow_output:
        for node in job.reactflow_output.nodes:
            if node.id == request.slide_id:
                slide_data = node.data
                break
    
    if not slide_data:
        raise HTTPException(status_code=404, detail="Slide not found")
    
    # Apply edit
    try:
        result = await orchestrator.apply_edit(
            request.instruction,
            request.slide_id,
            slide_data
        )
        
        # Update job with new data
        if result.success and job.reactflow_output:
            for node in job.reactflow_output.nodes:
                if node.id == request.slide_id:
                    node.data.update(result.updated_data)
                    break
            
            job_manager.update_job(request.job_id, reactflow_output=job.reactflow_output)
        
        return result
        
    except Exception as e:
        logger.error(f"Error editing slide: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/export", response_model=ExportResponse)
async def export_project(request: ExportRequest):
    """
    Export ReactFlow project.
    
    Args:
        request: Export request
    
    Returns:
        ExportResponse with download URL
    """
    job = job_manager.get_job(request.job_id)
    
    if not job or not job.reactflow_output:
        raise HTTPException(status_code=404, detail="Job or output not found")
    
    job_dir = job_manager.get_job_directory(request.job_id)
    export_dir = job_dir / "export"
    export_dir.mkdir(exist_ok=True)
    
    if request.format == "json":
        # Export as JSON
        export_file = export_dir / "reactflow.json"
        
        with open(export_file, 'w') as f:
            import json
            json.dump(job.reactflow_output.model_dump(mode='json'), f, indent=2, default=str)
        
        file_size = export_file.stat().st_size
        
    else:
        # Export as React app (TODO: implement)
        raise HTTPException(status_code=501, detail="React app export not yet implemented")
    
    return ExportResponse(
        download_url=f"/api/jobs/{request.job_id}/download/reactflow.json",
        format=request.format,
        size_bytes=file_size,
        expires_at=datetime.utcnow() + timedelta(hours=24)
    )


@router.get("/jobs/{job_id}/download/{filename}")
async def download_export(job_id: str, filename: str):
    """Download exported file."""
    job_dir = job_manager.get_job_directory(job_id)
    file_path = job_dir / "export" / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        file_path,
        media_type="application/json",
        filename=filename
    )


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "SlideFlow AI"}
