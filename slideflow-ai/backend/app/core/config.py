"""
Configuration management for SlideFlow AI backend.
"""
from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Environment
    ENVIRONMENT: str = "development"
    
    # Gemini API
    GEMINI_API_KEY: str
    GEMINI_MODEL_VISION: str = "gemini-2.5-flash"
    GEMINI_MODEL_TEXT: str = "gemini-2.5-flash"
    
    # Google Cloud Storage
    GCS_BUCKET_NAME: str = "slideflow-storage"
    GCS_PROJECT_ID: str = ""
    GCS_CREDENTIALS_PATH: str = "./credentials.json"
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    WORKERS: int = 4
    RELOAD: bool = True
    
    # CORS
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:5174,http://localhost:5175,http://localhost:3000"
    
    # File Upload
    MAX_FILE_SIZE: int = 1073741824  # 1GB
    ALLOWED_EXTENSIONS: str = "ppt,pptx"
    UPLOAD_DIR: str = "./uploads"
    TEMP_DIR: str = "./temp"
    
    # Processing
    MAX_SLIDES: int = 200
    PROCESSING_TIMEOUT: int = 300
    PARALLEL_AGENTS: bool = True
    
    # Redis
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./logs/app.log"
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 10
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins into a list."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]
    
    @property
    def allowed_extensions_list(self) -> List[str]:
        """Parse allowed extensions into a list."""
        return [ext.strip() for ext in self.ALLOWED_EXTENSIONS.split(",")]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create settings instance
settings = Settings()

# Ensure directories exist
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.TEMP_DIR, exist_ok=True)
os.makedirs(os.path.dirname(settings.LOG_FILE), exist_ok=True)
