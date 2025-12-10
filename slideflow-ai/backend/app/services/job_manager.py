"""
Job management service for tracking processing jobs.
"""
from typing import Dict, Optional, List
from datetime import datetime
from pathlib import Path
import json
from app.models.schemas import Job, SlideImage, ProcessedSlide, ReactFlowOutput
from app.core.config import settings
from app.core.logger import app_logger as logger
import uuid


class JobManager:
    """Manages processing jobs and their state."""
    
    def __init__(self):
        """Initialize job manager."""
        self.jobs: Dict[str, Job] = {}
        self.jobs_dir = Path(settings.TEMP_DIR) / "jobs"
        self.jobs_dir.mkdir(parents=True, exist_ok=True)
        logger.info("Job Manager initialized")
    
    def create_job(self, filename: str) -> Job:
        """
        Create a new processing job.
        
        Args:
            filename: Original filename
        
        Returns:
            New Job instance
        """
        job_id = str(uuid.uuid4())
        now = datetime.utcnow()
        
        job = Job(
            id=job_id,
            filename=filename,
            status="pending",
            created_at=now,
            updated_at=now,
            slides=[],
            processed_slides=[],
            progress=0.0
        )
        
        self.jobs[job_id] = job
        self._save_job(job)
        
        logger.info(f"Created job {job_id} for file {filename}")
        return job
    
    def get_job(self, job_id: str) -> Optional[Job]:
        """
        Get job by ID.
        
        Args:
            job_id: Job identifier
        
        Returns:
            Job instance or None
        """
        # Try memory first
        if job_id in self.jobs:
            return self.jobs[job_id]
        
        # Try loading from disk
        job = self._load_job(job_id)
        if job:
            self.jobs[job_id] = job
        
        return job
    
    def update_job(
        self,
        job_id: str,
        status: Optional[str] = None,
        slides: Optional[List[SlideImage]] = None,
        processed_slides: Optional[List[ProcessedSlide]] = None,
        reactflow_output: Optional[ReactFlowOutput] = None,
        error: Optional[str] = None,
        progress: Optional[float] = None
    ) -> Optional[Job]:
        """
        Update job state.
        
        Args:
            job_id: Job identifier
            status: New status
            slides: Slide images
            processed_slides: Processed slides
            reactflow_output: ReactFlow output
            error: Error message
            progress: Progress (0-1)
        
        Returns:
            Updated Job or None
        """
        job = self.get_job(job_id)
        if not job:
            logger.error(f"Job {job_id} not found")
            return None
        
        # Update fields
        if status:
            job.status = status
        if slides is not None:
            job.slides = slides
        if processed_slides is not None:
            job.processed_slides = processed_slides
        if reactflow_output is not None:
            job.reactflow_output = reactflow_output
        if error is not None:
            job.error = error
        if progress is not None:
            job.progress = progress
        
        job.updated_at = datetime.utcnow()
        
        self._save_job(job)
        logger.info(f"Updated job {job_id}: status={job.status}, progress={job.progress:.1%}")
        
        return job
    
    def delete_job(self, job_id: str) -> bool:
        """
        Delete a job.
        
        Args:
            job_id: Job identifier
        
        Returns:
            True if deleted, False otherwise
        """
        if job_id in self.jobs:
            del self.jobs[job_id]
        
        job_file = self.jobs_dir / f"{job_id}.json"
        if job_file.exists():
            job_file.unlink()
            logger.info(f"Deleted job {job_id}")
            return True
        
        return False
    
    def list_jobs(self, limit: int = 100) -> List[Job]:
        """
        List all jobs.
        
        Args:
            limit: Maximum number of jobs to return
        
        Returns:
            List of jobs
        """
        # Load all jobs from disk
        for job_file in self.jobs_dir.glob("*.json"):
            job_id = job_file.stem
            if job_id not in self.jobs:
                job = self._load_job(job_id)
                if job:
                    self.jobs[job_id] = job
        
        # Sort by created_at descending
        jobs = sorted(
            self.jobs.values(),
            key=lambda j: j.created_at,
            reverse=True
        )
        
        return jobs[:limit]
    
    def _save_job(self, job: Job):
        """Save job to disk."""
        job_file = self.jobs_dir / f"{job.id}.json"
        
        try:
            with open(job_file, 'w') as f:
                json.dump(job.model_dump(mode='json'), f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Error saving job {job.id}: {str(e)}")
    
    def _load_job(self, job_id: str) -> Optional[Job]:
        """Load job from disk."""
        job_file = self.jobs_dir / f"{job_id}.json"
        
        if not job_file.exists():
            return None
        
        try:
            with open(job_file, 'r') as f:
                data = json.load(f)
                return Job(**data)
        except Exception as e:
            logger.error(f"Error loading job {job_id}: {str(e)}")
            return None
    
    def get_job_directory(self, job_id: str) -> Path:
        """
        Get the working directory for a job.
        
        Args:
            job_id: Job identifier
        
        Returns:
            Path to job directory
        """
        job_dir = Path(settings.TEMP_DIR) / "jobs" / job_id
        job_dir.mkdir(parents=True, exist_ok=True)
        return job_dir


# Global job manager instance
job_manager = JobManager()
