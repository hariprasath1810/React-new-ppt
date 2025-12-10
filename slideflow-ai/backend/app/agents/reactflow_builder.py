"""
ReactFlow Builder Agent and Master Orchestrator.
"""
from typing import List, Dict, Any
from datetime import datetime
from app.models.schemas import (
    ProcessedSlide, ReactFlowOutput, ReactFlowNode, ReactFlowEdge,
    ThemeOutput
)
from app.agents.agents import BaseAgent
from app.services.gemini_client import gemini_client
from app.agents.prompts import REACTFLOW_BUILDER_PROMPT, GLOBAL_SYSTEM_INSTRUCTION
from app.core.logger import app_logger as logger
import json


class ReactFlowBuilderAgent(BaseAgent):
    """Agent 7: Convert processed slides into ReactFlow nodes and edges."""
    
    def __init__(self):
        super().__init__("ReactFlowBuilderAgent")
    
    async def process(
        self,
        processed_slides: List[ProcessedSlide],
        theme: ThemeOutput
    ) -> ReactFlowOutput:
        """
        Build ReactFlow graph from processed slides.
        
        Args:
            processed_slides: List of fully processed slides
            theme: Global theme
        
        Returns:
            ReactFlowOutput with nodes and edges
        """
        logger.info(f"Building ReactFlow graph for {len(processed_slides)} slides")
        
        # Prepare slide data for context
        slides_data = []
        for slide in processed_slides:
            slide_data = {
                "slide_id": slide.id,
                "index": slide.index,
                "image_url": slide.image.image_url,
                "thumbnail_url": slide.image.thumbnail_url,
            }
            
            if slide.content_structure:
                slide_data["type"] = slide.content_structure.type
                slide_data["markdown"] = slide.content_structure.markdown
                slide_data["structured_blocks"] = [b.model_dump() for b in slide.content_structure.structured_blocks]
            
            if slide.template_layout:
                slide_data["template_id"] = slide.template_layout.template_id
                slide_data["element_layouts"] = [l.model_dump() for l in slide.template_layout.element_layouts]
            
            if slide.animation:
                slide_data["animations"] = [a.model_dump() for a in slide.animation.animations]
                slide_data["camera_transition"] = slide.animation.camera_transition.model_dump()
            
            slides_data.append(slide_data)
        
        context = {
            "slides": slides_data,
            "theme": theme.model_dump(),
            "total_slides": len(processed_slides)
        }
        
        prompt = self._build_prompt(REACTFLOW_BUILDER_PROMPT, context)
        
        schema = {
            "type": "object",
            "properties": {
                "nodes": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string"},
                            "type": {"type": "string"},
                            "position": {
                                "type": "object",
                                "properties": {
                                    "x": {"type": "number"},
                                    "y": {"type": "number"}
                                },
                                "required": ["x", "y"]
                            },
                            "data": {
                                "type": "object",
                                "properties": {
                                    "slide_id": {"type": "string"},
                                    "index": {"type": "integer"},
                                    "markdown": {"type": "string"}
                                }
                            }
                        },
                        "required": ["id", "type", "position", "data"]
                    }
                },
                "edges": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string"},
                            "source": {"type": "string"},
                            "target": {"type": "string"},
                            "type": {"type": "string"},
                            "animated": {"type": "boolean"},
                            "label": {"type": ["string", "null"]}
                        },
                        "required": ["id", "source", "target", "type", "animated"]
                    }
                },
                "metadata": {
                    "type": "object",
                    "properties": {
                        "description": {"type": "string"}
                    }
                }
            },
            "required": ["nodes", "edges", "metadata"]
        }
        
        result = await gemini_client.generate_text(
            prompt=prompt,
            response_schema=schema,
            temperature=0.1
        )
        
        # Parse into Pydantic models
        nodes = []
        for node_dict in result["nodes"]:
            node = ReactFlowNode(**node_dict)
            # Scale coordinates to prevent overlap with large 1200px cards
            # Gemini typically returns coordinates in 0-1000 range
            node.position.x *= 3.0
            node.position.y *= 3.0
            nodes.append(node)
            
        edges = [ReactFlowEdge(**edge) for edge in result["edges"]]
        
        # Add metadata
        metadata = result.get("metadata", {})
        metadata.update({
            "theme_id": theme.theme_id,
            "total_slides": len(processed_slides),
            "version": "1.0",
            "created_at": datetime.utcnow().isoformat()
        })
        
        return ReactFlowOutput(
            nodes=nodes,
            edges=edges,
            metadata=metadata
        )
    
    def build_simple_flow(
        self,
        processed_slides: List[ProcessedSlide],
        theme: ThemeOutput
    ) -> ReactFlowOutput:
        """
        Build a simple ReactFlow graph without AI (fallback method).
        
        Args:
            processed_slides: List of processed slides
            theme: Global theme
        
        Returns:
            ReactFlowOutput with basic layout
        """
        logger.info(f"Building simple ReactFlow graph for {len(processed_slides)} slides")
        
        nodes = []
        edges = []
        
        # Layout configuration
        slides_per_row = 4
        # Width is 1200, so we need >1200 spacing. 
        horizontal_spacing = 2000 
        vertical_spacing = 1500
        
        for i, slide in enumerate(processed_slides):
            # Calculate position
            row = i // slides_per_row
            col = i % slides_per_row
            x = col * horizontal_spacing
            y = row * vertical_spacing
            
            # Build node data
            node_data = {
                "slide_id": slide.id,
                "index": slide.index,
                "image_url": slide.image.image_url,
                "thumbnail_url": slide.image.thumbnail_url,
            }
            
            if slide.content_structure:
                node_data["type"] = slide.content_structure.type
                node_data["markdown"] = slide.content_structure.markdown
                node_data["template_id"] = slide.template_layout.template_id if slide.template_layout else "default"
            
            if slide.theme:
                node_data["theme"] = slide.theme.model_dump()
            else:
                node_data["theme"] = theme.model_dump()
            
            # Create node
            node = ReactFlowNode(
                id=slide.id,
                type="slideNode",
                position={"x": x, "y": y},
                data=node_data
            )
            nodes.append(node)
            
            # Create edge to next slide
            if i < len(processed_slides) - 1:
                edge = ReactFlowEdge(
                    id=f"edge_{slide.id}_{processed_slides[i+1].id}",
                    source=slide.id,
                    target=processed_slides[i+1].id,
                    type="smoothstep",
                    animated=True
                )
                edges.append(edge)
        
        metadata = {
            "theme_id": theme.theme_id,
            "total_slides": len(processed_slides),
            "version": "1.0",
            "created_at": datetime.utcnow().isoformat(),
            "layout": "simple_grid"
        }
        
        return ReactFlowOutput(
            nodes=nodes,
            edges=edges,
            metadata=metadata
        )
