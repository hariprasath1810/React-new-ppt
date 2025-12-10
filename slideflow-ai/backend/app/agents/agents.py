"""
Agent implementations for SlideFlow AI.
Each agent is responsible for a specific part of the slide processing pipeline.
"""
from typing import Dict, Any, List, Optional
from app.services.gemini_client import gemini_client
from app.models.schemas import (
    OCRVisionOutput, ContentStructureOutput, TemplateLayoutOutput,
    AnimationOutput, ThemeOutput, ReactFlowOutput, QAValidationOutput,
    EditResponse
)
from app.agents.prompts import (
    GLOBAL_SYSTEM_INSTRUCTION, OCR_VISION_PROMPT, CONTENT_STRUCTURE_PROMPT,
    TEMPLATE_LAYOUT_PROMPT, ANIMATION_PROMPT, THEME_PROMPT,
    REACTFLOW_BUILDER_PROMPT, QA_VALIDATION_PROMPT, EDITOR_PROMPT
)
from app.core.logger import app_logger as logger
import json


class BaseAgent:
    """Base class for all agents."""
    
    def __init__(self, name: str):
        self.name = name
        logger.info(f"Initialized {name}")
    
    def _build_prompt(self, base_prompt: str, context: Dict[str, Any]) -> str:
        """Build a complete prompt with system instruction and context."""
        prompt_parts = [
            GLOBAL_SYSTEM_INSTRUCTION,
            "",
            base_prompt,
            "",
            "Context:",
            json.dumps(context, indent=2)
        ]
        return "\n".join(prompt_parts)


class OCRVisionAgent(BaseAgent):
    """Agent 2: Extract text blocks, images, and bounding boxes from slides."""
    
    def __init__(self):
        super().__init__("OCRVisionAgent")
    
    async def process(self, slide_id: str, image_path: str) -> OCRVisionOutput:
        """
        Extract content from slide image.
        
        Args:
            slide_id: Unique slide identifier
            image_path: Path to slide image
        
        Returns:
            OCRVisionOutput with extracted blocks
        """
        logger.info(f"Processing slide {slide_id} with OCR Vision")
        
        context = {"slide_id": slide_id}
        prompt = self._build_prompt(OCR_VISION_PROMPT, context)
        
        # Define response schema
        schema = {
            "type": "object",
            "properties": {
                "slide_id": {"type": "string"},
                "blocks": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string"},
                            "bbox": {
                                "type": "object",
                                "properties": {
                                    "x": {"type": "number"},
                                    "y": {"type": "number"},
                                    "w": {"type": "number"},
                                    "h": {"type": "number"}
                                },
                                "required": ["x", "y", "w", "h"]
                            },
                            "type": {"type": "string", "enum": ["text", "image", "table", "chart", "shape"]},
                            "text": {"type": "string"},
                            "confidence": {"type": "number"},
                            "metadata": {
                                "type": "object",
                                "properties": {
                                    "original_style": {"type": "string"},
                                    "is_header": {"type": "boolean"}
                                }
                            }
                        },
                        "required": ["id", "bbox", "type", "confidence"]
                    }
                },
                "detected_language": {"type": "string"},
                "overall_confidence": {"type": "number"}
            },
            "required": ["slide_id", "blocks", "detected_language", "overall_confidence"]
        }
        
        result = await gemini_client.analyze_image_with_prompt(
            image_path=image_path,
            prompt=prompt,
            response_schema=schema,
            temperature=0.1
        )
        
        return OCRVisionOutput(**result)


class ContentStructuringAgent(BaseAgent):
    """Agent 3: Convert OCR blocks to structured Markdown content."""
    
    def __init__(self):
        super().__init__("ContentStructuringAgent")
    
    async def process(self, slide_id: str, ocr_output: OCRVisionOutput) -> ContentStructureOutput:
        """
        Structure the extracted content.
        
        Args:
            slide_id: Unique slide identifier
            ocr_output: Output from OCR Vision Agent
        
        Returns:
            ContentStructureOutput with Markdown and semantic blocks
        """
        logger.info(f"Structuring content for slide {slide_id}")
        
        context = {
            "slide_id": slide_id,
            "ocr_blocks": [block.model_dump() for block in ocr_output.blocks]
        }
        prompt = self._build_prompt(CONTENT_STRUCTURE_PROMPT, context)
        
        schema = {
            "type": "object",
            "properties": {
                "slide_id": {"type": "string"},
                "type": {"type": "string", "enum": ["title", "section", "two-col", "image-heavy", "chart", "bullets", "quote", "full-image"]},
                "markdown": {"type": "string"},
                "structured_blocks": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string"},
                            "role": {"type": "string"},
                            "content": {"type": "string"},
                            "level": {"type": "integer"},
                            "original_block_id": {"type": "string"}
                        },
                        "required": ["id", "role", "content", "level", "original_block_id"]
                    }
                }
            },
            "required": ["slide_id", "type", "markdown", "structured_blocks"]
        }
        
        result = await gemini_client.generate_text(
            prompt=prompt,
            response_schema=schema,
            temperature=0.1
        )
        
        return ContentStructureOutput(**result)


class TemplateLayoutAgent(BaseAgent):
    """Agent 4: Select template and compute element positions."""
    
    def __init__(self):
        super().__init__("TemplateLayoutAgent")
    
    async def process(
        self,
        slide_id: str,
        content_structure: ContentStructureOutput,
        ocr_output: OCRVisionOutput
    ) -> TemplateLayoutOutput:
        """
        Choose template and layout elements.
        
        Args:
            slide_id: Unique slide identifier
            content_structure: Structured content
            ocr_output: Original OCR data
        
        Returns:
            TemplateLayoutOutput with template and positions
        """
        logger.info(f"Computing layout for slide {slide_id}")
        
        context = {
            "slide_id": slide_id,
            "slide_type": content_structure.type,
            "structured_blocks": [block.model_dump() for block in content_structure.structured_blocks],
            "original_bboxes": [{"id": block.id, "bbox": block.bbox.model_dump()} for block in ocr_output.blocks]
        }
        prompt = self._build_prompt(TEMPLATE_LAYOUT_PROMPT, context)
        
        schema = {
            "type": "object",
            "properties": {
                "slide_id": {"type": "string"},
                "template_id": {"type": "string"},
                "element_layouts": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "block_id": {"type": "string"},
                            "x": {"type": "number"},
                            "y": {"type": "number"},
                            "w": {"type": "number"},
                            "h": {"type": "number"},
                            "z_index": {"type": "integer"}
                        },
                        "required": ["block_id", "x", "y", "w", "h", "z_index"]
                    }
                },
                "background_color": {"type": ["string", "null"]},
                "background_image": {"type": ["string", "null"]}
            },
            "required": ["slide_id", "template_id", "element_layouts"]
        }
        
        result = await gemini_client.generate_text(
            prompt=prompt,
            response_schema=schema,
            temperature=0.1
        )
        
        return TemplateLayoutOutput(**result)


class AnimationAgent(BaseAgent):
    """Agent 5: Generate animations for elements and transitions."""
    
    def __init__(self):
        super().__init__("AnimationAgent")
    
    async def process(
        self,
        slide_id: str,
        content_structure: ContentStructureOutput,
        template_layout: TemplateLayoutOutput
    ) -> AnimationOutput:
        """
        Generate animations.
        
        Args:
            slide_id: Unique slide identifier
            content_structure: Structured content
            template_layout: Layout information
        
        Returns:
            AnimationOutput with element animations and transitions
        """
        logger.info(f"Generating animations for slide {slide_id}")
        
        context = {
            "slide_id": slide_id,
            "slide_type": content_structure.type,
            "template_id": template_layout.template_id,
            "elements": [
                {
                    "id": block.id,
                    "role": block.role,
                    "layout": next((l.model_dump() for l in template_layout.element_layouts if l.block_id == block.id), None)
                }
                for block in content_structure.structured_blocks
            ]
        }
        prompt = self._build_prompt(ANIMATION_PROMPT, context)
        
        schema = {
            "type": "object",
            "properties": {
                "slide_id": {"type": "string"},
                "animations": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "element_id": {"type": "string"},
                            "type": {"type": "string"},
                            "duration": {"type": "number"},
                            "delay": {"type": "number"},
                            "easing": {"type": "string"}
                        },
                        "required": ["element_id", "type", "duration", "delay", "easing"]
                    }
                },
                "camera_transition": {
                    "type": "object",
                    "properties": {
                        "type": {"type": "string"},
                        "duration": {"type": "integer"},
                        "easing": {"type": "string"}
                    },
                    "required": ["type", "duration", "easing"]
                }
            },
            "required": ["slide_id", "animations", "camera_transition"]
        }
        
        result = await gemini_client.generate_text(
            prompt=prompt,
            response_schema=schema,
            temperature=0.2
        )
        
        return AnimationOutput(**result)


class ThemeAgent(BaseAgent):
    """Agent 6: Extract or generate presentation theme."""
    
    def __init__(self):
        super().__init__("ThemeAgent")
    
    async def process(self, image_paths: List[str]) -> ThemeOutput:
        """
        Extract theme from slide images.
        
        Args:
            image_paths: Paths to slide images (can analyze multiple)
        
        Returns:
            ThemeOutput with colors and typography
        """
        logger.info(f"Extracting theme from {len(image_paths)} slides")
        
        context = {
            "num_slides": len(image_paths),
            "task": "Extract consistent theme across all slides"
        }
        prompt = self._build_prompt(THEME_PROMPT, context)
        
        schema = {
            "type": "object",
            "properties": {
                "theme_id": {"type": "string"},
                "colors": {"type": "array", "items": {"type": "string"}},
                "primary_color": {"type": "string"},
                "secondary_color": {"type": "string"},
                "background_color": {"type": "string"},
                "text_color": {"type": "string"},
                "font_family": {"type": "string"},
                "font_size_base": {"type": "integer"}
            },
            "required": ["theme_id", "colors", "primary_color", "secondary_color", "background_color", "text_color", "font_family", "font_size_base"]
        }
        
        # Analyze multiple images for consistent theme
        if len(image_paths) > 1:
            result = await gemini_client.analyze_multiple_images(
                image_paths=image_paths[:5],  # Analyze up to 5 slides
                prompt=prompt,
                response_schema=schema,
                temperature=0.1
            )
        else:
            result = await gemini_client.analyze_image_with_prompt(
                image_path=image_paths[0],
                prompt=prompt,
                response_schema=schema,
                temperature=0.1
            )
        
        return ThemeOutput(**result)


class QAValidationAgent(BaseAgent):
    """Agent 8: Validate processed slide data."""
    
    def __init__(self):
        super().__init__("QAValidationAgent")
    
    async def process(
        self,
        slide_id: str,
        ocr_output: OCRVisionOutput,
        content_structure: ContentStructureOutput,
        template_layout: TemplateLayoutOutput,
        animation: AnimationOutput,
        theme: ThemeOutput
    ) -> QAValidationOutput:
        """
        Validate all agent outputs for a slide.
        
        Args:
            slide_id: Unique slide identifier
            ocr_output: OCR results
            content_structure: Structured content
            template_layout: Layout data
            animation: Animation data
            theme: Theme data
        
        Returns:
            QAValidationOutput with validation results
        """
        logger.info(f"Validating slide {slide_id}")
        
        context = {
            "slide_id": slide_id,
            "ocr_output": ocr_output.model_dump(),
            "content_structure": content_structure.model_dump(),
            "template_layout": template_layout.model_dump(),
            "animation": animation.model_dump(),
            "theme": theme.model_dump()
        }
        prompt = self._build_prompt(QA_VALIDATION_PROMPT, context)
        
        schema = {
            "type": "object",
            "properties": {
                "is_valid": {"type": "boolean"},
                "issues": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "severity": {"type": "string"},
                            "slide_id": {"type": ["string", "null"]},
                            "agent": {"type": "string"},
                            "message": {"type": "string"},
                            "suggestion": {"type": ["string", "null"]}
                        },
                        "required": ["severity", "agent", "message"]
                    }
                },
                "overall_score": {"type": "number"}
            },
            "required": ["is_valid", "issues", "overall_score"]
        }
        
        result = await gemini_client.generate_text(
            prompt=prompt,
            response_schema=schema,
            temperature=0.1
        )
        
        return QAValidationOutput(**result)


class EditorInteractionAgent(BaseAgent):
    """Agent 9: Process natural language editing instructions."""
    
    def __init__(self):
        super().__init__("EditorInteractionAgent")
    
    async def process(
        self,
        instruction: str,
        slide_id: str,
        current_data: Dict[str, Any]
    ) -> EditResponse:
        """
        Apply natural language edit to slide.
        
        Args:
            instruction: User's editing instruction
            slide_id: Target slide ID
            current_data: Current slide data
        
        Returns:
            EditResponse with updated data
        """
        logger.info(f"Processing edit instruction for slide {slide_id}: {instruction}")
        
        context = {
            "instruction": instruction,
            "slide_id": slide_id,
            "current_data": current_data
        }
        prompt = self._build_prompt(EDITOR_PROMPT, context)
        
        schema = {
            "type": "object",
            "properties": {
                "success": {"type": "boolean"},
                "slide_id": {"type": "string"},
                "updated_data": {
                    "type": "object",
                    "properties": {
                        "label": {"type": "string"},
                        "markdown": {"type": "string"},
                        "backgroundColor": {"type": "string"}
                    }
                },
                "message": {"type": "string"}
            },
            "required": ["success", "slide_id", "updated_data", "message"]
        }
        
        result = await gemini_client.generate_text(
            prompt=prompt,
            response_schema=schema,
            temperature=0.2
        )
        
        return EditResponse(**result)
