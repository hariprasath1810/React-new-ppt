"""
Gemini API client for SlideFlow AI.
"""
import google.generativeai as genai
from typing import Optional, Dict, Any, List
from PIL import Image
import json
from app.core.config import settings
from app.core.logger import app_logger as logger


class GeminiClient:
    """Client for interacting with Google Gemini API."""
    
    def __init__(self):
        """Initialize Gemini client."""
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.vision_model = genai.GenerativeModel(settings.GEMINI_MODEL_VISION)
        self.text_model = genai.GenerativeModel(settings.GEMINI_MODEL_TEXT)
        logger.info(f"Gemini client initialized with models: {settings.GEMINI_MODEL_VISION}, {settings.GEMINI_MODEL_TEXT}")
    
    async def analyze_image_with_prompt(
        self,
        image_path: str,
        prompt: str,
        response_schema: Optional[Dict[str, Any]] = None,
        temperature: float = 0.1
    ) -> Dict[str, Any]:
        """
        Analyze an image with a custom prompt.
        
        Args:
            image_path: Path to the image file
            prompt: Analysis prompt
            response_schema: Optional JSON schema for structured output
            temperature: Model temperature (0.0-1.0)
        
        Returns:
            Parsed JSON response
        """
        try:
            # Load image
            image = Image.open(image_path)
            
            # Build generation config
            generation_config = {
                "temperature": temperature,
                "top_p": 0.95,
                "top_k": 40,
                "max_output_tokens": 8192,
            }
            
            if response_schema:
                generation_config["response_mime_type"] = "application/json"
                generation_config["response_schema"] = response_schema
            
            # Generate content
            response = self.vision_model.generate_content(
                [prompt, image],
                generation_config=generation_config
            )
            
            # Parse response
            if response_schema:
                return json.loads(response.text)
            else:
                return {"text": response.text}
                
        except Exception as e:
            logger.error(f"Error analyzing image: {str(e)}")
            raise
    
    async def generate_text(
        self,
        prompt: str,
        response_schema: Optional[Dict[str, Any]] = None,
        temperature: float = 0.1
    ) -> Dict[str, Any]:
        """
        Generate text response from prompt.
        
        Args:
            prompt: Text prompt
            response_schema: Optional JSON schema for structured output
            temperature: Model temperature
        
        Returns:
            Parsed JSON response or text
        """
        try:
            generation_config = {
                "temperature": temperature,
                "top_p": 0.95,
                "top_k": 40,
                "max_output_tokens": 8192,
            }
            
            if response_schema:
                generation_config["response_mime_type"] = "application/json"
                generation_config["response_schema"] = response_schema
            
            response = self.text_model.generate_content(
                prompt,
                generation_config=generation_config
            )
            
            if response_schema:
                return json.loads(response.text)
            else:
                return {"text": response.text}
                
        except Exception as e:
            logger.error(f"Error generating text: {str(e)}")
            raise
    
    async def analyze_multiple_images(
        self,
        image_paths: List[str],
        prompt: str,
        response_schema: Optional[Dict[str, Any]] = None,
        temperature: float = 0.1
    ) -> Dict[str, Any]:
        """
        Analyze multiple images together.
        
        Args:
            image_paths: List of image paths
            prompt: Analysis prompt
            response_schema: Optional JSON schema
            temperature: Model temperature
        
        Returns:
            Parsed response
        """
        try:
            # Load all images
            images = [Image.open(path) for path in image_paths]
            
            generation_config = {
                "temperature": temperature,
                "top_p": 0.95,
                "top_k": 40,
                "max_output_tokens": 8192,
            }
            
            if response_schema:
                generation_config["response_mime_type"] = "application/json"
                generation_config["response_schema"] = response_schema
            
            # Build content list
            content = [prompt] + images
            
            response = self.vision_model.generate_content(
                content,
                generation_config=generation_config
            )
            
            if response_schema:
                return json.loads(response.text)
            else:
                return {"text": response.text}
                
        except Exception as e:
            logger.error(f"Error analyzing multiple images: {str(e)}")
            raise


# Global client instance
gemini_client = GeminiClient()
