"""
Test suite for SlideFlow AI backend.
"""
import pytest
from fastapi.testclient import TestClient
from pathlib import Path
from app.main import app
from app.services.job_manager import job_manager

client = TestClient(app)


class TestHealthCheck:
    """Test health check endpoint."""
    
    def test_health_endpoint(self):
        """Test health check returns 200."""
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


class TestUpload:
    """Test file upload functionality."""
    
    def test_upload_invalid_extension(self):
        """Test upload with invalid file extension."""
        files = {"file": ("test.txt", b"test content", "text/plain")}
        response = client.post("/api/upload", files=files)
        assert response.status_code == 400
        assert "Invalid file type" in response.json()["detail"]
    
    def test_upload_too_large(self):
        """Test upload with file too large."""
        # Create a mock large file
        large_content = b"x" * (101 * 1024 * 1024)  # 101 MB
        files = {"file": ("test.pptx", large_content, "application/vnd.openxmlformats-officedocument.presentationml.presentation")}
        response = client.post("/api/upload", files=files)
        assert response.status_code == 400
        assert "too large" in response.json()["detail"].lower()


class TestJobStatus:
    """Test job status endpoints."""
    
    def test_get_nonexistent_job(self):
        """Test getting status of non-existent job."""
        response = client.get("/api/jobs/nonexistent-job-id")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()


class TestAgents:
    """Test agent functionality."""
    
    @pytest.mark.asyncio
    async def test_ocr_vision_agent(self):
        """Test OCR Vision Agent."""
        from app.agents.agents import OCRVisionAgent
        
        agent = OCRVisionAgent()
        assert agent.name == "OCRVisionAgent"
    
    @pytest.mark.asyncio
    async def test_content_structuring_agent(self):
        """Test Content Structuring Agent."""
        from app.agents.agents import ContentStructuringAgent
        
        agent = ContentStructuringAgent()
        assert agent.name == "ContentStructuringAgent"


class TestModels:
    """Test Pydantic models."""
    
    def test_bounding_box_validation(self):
        """Test BoundingBox model validation."""
        from app.models.schemas import BoundingBox
        
        # Valid bounding box
        bbox = BoundingBox(x=0.1, y=0.2, w=0.5, h=0.3)
        assert bbox.x == 0.1
        assert bbox.y == 0.2
        
        # Invalid bounding box (negative values)
        with pytest.raises(Exception):
            BoundingBox(x=-0.1, y=0.2, w=0.5, h=0.3)
    
    def test_slide_image_model(self):
        """Test SlideImage model."""
        from app.models.schemas import SlideImage
        
        slide = SlideImage(
            id="slide_1",
            index=0,
            image_url="http://example.com/slide.jpg",
            width=1920,
            height=1080
        )
        assert slide.id == "slide_1"
        assert slide.index == 0


class TestJobManager:
    """Test job manager functionality."""
    
    def test_create_job(self):
        """Test job creation."""
        job = job_manager.create_job("test.pptx")
        assert job.filename == "test.pptx"
        assert job.status == "pending"
        assert job.progress == 0.0
    
    def test_get_job(self):
        """Test getting a job."""
        job = job_manager.create_job("test2.pptx")
        retrieved = job_manager.get_job(job.id)
        assert retrieved is not None
        assert retrieved.id == job.id
    
    def test_update_job(self):
        """Test updating a job."""
        job = job_manager.create_job("test3.pptx")
        updated = job_manager.update_job(job.id, status="processing", progress=0.5)
        assert updated.status == "processing"
        assert updated.progress == 0.5


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
