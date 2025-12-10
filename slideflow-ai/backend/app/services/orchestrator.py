"""
Master Orchestrator - Coordinates all agents in the processing pipeline.
"""
import asyncio
from typing import List, Dict, Any
from pathlib import Path
from app.models.schemas import (
    Job, ProcessedSlide, SlideImage, ReactFlowOutput, ThemeOutput
)
from app.agents.agents import (
    OCRVisionAgent, ContentStructuringAgent, TemplateLayoutAgent,
    AnimationAgent, ThemeAgent, QAValidationAgent, EditorInteractionAgent
)
from app.agents.reactflow_builder import ReactFlowBuilderAgent
from app.core.config import settings
from app.core.logger import app_logger as logger
from datetime import datetime


class MasterOrchestrator:
    """
    Orchestrates the entire slide processing pipeline.
    Coordinates all agents to convert PPT slides into ReactFlow output.
    """
    
    def __init__(self):
        """Initialize all agents."""
        self.ocr_vision_agent = OCRVisionAgent()
        self.content_structuring_agent = ContentStructuringAgent()
        self.template_layout_agent = TemplateLayoutAgent()
        self.animation_agent = AnimationAgent()
        self.theme_agent = ThemeAgent()
        self.qa_validation_agent = QAValidationAgent()
        self.editor_interaction_agent = EditorInteractionAgent()
        self.reactflow_builder_agent = ReactFlowBuilderAgent()
        
        logger.info("Master Orchestrator initialized with all agents")
    
    async def process_job(
        self,
        job: Job,
        slide_images: List[SlideImage],
        image_dir: Path
    ) -> ReactFlowOutput:
        """
        Process a complete job through the agent pipeline.
        
        Args:
            job: Job object
            slide_images: List of slide images
            image_dir: Directory containing slide images
        
        Returns:
            ReactFlowOutput with complete ReactFlow graph
        """
        logger.info(f"Starting job processing: {job.id} with {len(slide_images)} slides")
        
        try:
            # Step 1: Extract theme from slides (analyze first 5 slides)
            logger.info("Step 1: Extracting theme...")
            theme = await self._extract_theme(slide_images[:5], image_dir)
            
            # Step 2: Process each slide through agents
            logger.info("Step 2: Processing slides...")
            processed_slides = await self._process_slides(
                slide_images,
                image_dir,
                theme,
                job
            )
            
            # User explicitly requested to remove first 2 slides
            if len(processed_slides) > 2:
                logger.info("Removing first 2 slides as requested")
                processed_slides = processed_slides[2:]
                # Re-index slides so they start from 0
                for i, slide in enumerate(processed_slides):
                    slide.index = i
            
            # Step 3: Build ReactFlow graph
            logger.info("Step 3: Building ReactFlow graph...")
            reactflow_output = await self._build_reactflow(processed_slides, theme)
            
            logger.info(f"Job {job.id} processing completed successfully")
            return reactflow_output
            
        except Exception as e:
            logger.error(f"Error processing job {job.id}: {str(e)}")
            raise
    
    async def _extract_theme(
        self,
        slide_images: List[SlideImage],
        image_dir: Path
    ) -> ThemeOutput:
        """Extract theme from slides."""
        image_paths = [
            str(image_dir / f"slide_{img.index}.jpg")
            for img in slide_images
        ]
        
        # Filter to only existing files
        existing_paths = [p for p in image_paths if Path(p).exists()]
        
        if not existing_paths:
            logger.warning("No slide images found, using default theme")
            return self._get_default_theme()
        
        try:
            theme = await self.theme_agent.process(existing_paths)
            return theme
        except Exception as e:
            logger.error(f"Error extracting theme: {str(e)}, using default")
            return self._get_default_theme()
    
    async def _process_slides(
        self,
        slide_images: List[SlideImage],
        image_dir: Path,
        theme: ThemeOutput,
        job: Job
    ) -> List[ProcessedSlide]:
        """Process all slides through the agent pipeline."""
        processed_slides = []
        total_slides = len(slide_images)
        
        if settings.PARALLEL_AGENTS:
            # Process slides in parallel
            tasks = [
                self._process_single_slide(img, image_dir, theme, i, total_slides)
                for i, img in enumerate(slide_images)
            ]
            processed_slides = await asyncio.gather(*tasks)
        else:
            # Process slides sequentially
            for i, img in enumerate(slide_images):
                slide = await self._process_single_slide(img, image_dir, theme, i, total_slides)
                processed_slides.append(slide)
                
                # Update job progress
                job.progress = (i + 1) / total_slides
                logger.info(f"Progress: {job.progress:.1%}")
        
        return processed_slides
    
    async def _process_single_slide(
        self,
        slide_image: SlideImage,
        image_dir: Path,
        theme: ThemeOutput,
        index: int,
        total: int
    ) -> ProcessedSlide:
        """
        Process a single slide through all agents.
        
        Args:
            slide_image: Slide image metadata
            image_dir: Directory containing images
            theme: Global theme
            index: Slide index
            total: Total number of slides
        
        Returns:
            ProcessedSlide with all agent outputs
        """
        slide_id = slide_image.id
        image_path = image_dir / f"slide_{slide_image.index}.jpg"
        
        logger.info(f"Processing slide {index + 1}/{total}: {slide_id}")
        
        try:
            # Agent 2: OCR + Vision
            ocr_output = await self.ocr_vision_agent.process(slide_id, str(image_path))
            
            # Agent 3: Content Structuring
            content_structure = await self.content_structuring_agent.process(slide_id, ocr_output)
            
            # Agent 4: Template & Layout
            template_layout = await self.template_layout_agent.process(
                slide_id, content_structure, ocr_output
            )
            
            # Agent 5: Animation
            animation = await self.animation_agent.process(
                slide_id, content_structure, template_layout
            )
            
            # Agent 8: QA & Validation
            validation = await self.qa_validation_agent.process(
                slide_id, ocr_output, content_structure, template_layout, animation, theme
            )
            
            # Log validation issues
            if validation.issues:
                for issue in validation.issues:
                    if issue.severity == "error":
                        logger.error(f"Validation error in {slide_id}: {issue.message}")
                    elif issue.severity == "warning":
                        logger.warning(f"Validation warning in {slide_id}: {issue.message}")
            
            return ProcessedSlide(
                id=slide_id,
                index=slide_image.index,
                image=slide_image,
                ocr_vision=ocr_output,
                content_structure=content_structure,
                template_layout=template_layout,
                animation=animation,
                theme=theme,
                validation=validation
            )
            
        except Exception as e:
            logger.error(f"Error processing slide {slide_id}: {str(e)}")
            # Return minimal slide on error
            return ProcessedSlide(
                id=slide_id,
                index=slide_image.index,
                image=slide_image
            )
    
    async def _build_reactflow(
        self,
        processed_slides: List[ProcessedSlide],
        theme: ThemeOutput
    ) -> ReactFlowOutput:
        """Build ReactFlow graph from processed slides."""
        try:
            # Try AI-powered ReactFlow building
            return await self.reactflow_builder_agent.process(processed_slides, theme)
        except Exception as e:
            logger.error(f"Error building ReactFlow with AI: {str(e)}, using simple layout")
            # Fallback to simple layout
            return self.reactflow_builder_agent.build_simple_flow(processed_slides, theme)
    
    async def apply_edit(
        self,
        instruction: str,
        slide_id: str,
        current_data: Dict[str, Any]
    ):
        """
        Apply natural language edit to a slide.
        
        Args:
            instruction: User's editing instruction
            slide_id: Target slide ID
            current_data: Current slide data
        
        Returns:
            EditResponse with updated data
        """
        return await self.editor_interaction_agent.process(
            instruction, slide_id, current_data
        )
    
    def _get_default_theme(self) -> ThemeOutput:
        """Get default theme as fallback."""
        return ThemeOutput(
            theme_id="modern-light",
            colors=["#1a1a1a", "#ffffff", "#0066cc", "#4ecdc4", "#ff6b6b"],
            primary_color="#0066cc",
            secondary_color="#4ecdc4",
            background_color="#ffffff",
            text_color="#1a1a1a",
            font_family="Inter",
            font_size_base=16
        )


# Global orchestrator instance
orchestrator = MasterOrchestrator()
