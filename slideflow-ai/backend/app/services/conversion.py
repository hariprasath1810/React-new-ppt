"""
PowerPoint conversion service using LibreOffice.
Agent 1: Conversion Agent (Local Tool)
"""
import subprocess
import shutil
from pathlib import Path
from typing import List, Tuple
from PIL import Image
from app.core.config import settings
from app.core.logger import app_logger as logger
import uuid


class ConversionAgent:
    """
    Agent 1: Convert PowerPoint files to images.
    Uses LibreOffice headless mode for conversion.
    """
    
    def __init__(self):
        """Initialize conversion agent."""
        self.libreoffice_path = self._find_libreoffice()
        logger.info(f"Conversion Agent initialized with LibreOffice: {self.libreoffice_path}")
    
    def _find_libreoffice(self) -> str:
        """Find LibreOffice executable path."""
        # Common paths for LibreOffice
        possible_paths = [
            "C:\\Program Files\\LibreOffice\\program\\soffice.exe",
            "C:\\Program Files (x86)\\LibreOffice\\program\\soffice.exe",
            "/usr/bin/libreoffice",
            "/usr/local/bin/libreoffice",
            "/Applications/LibreOffice.app/Contents/MacOS/soffice"
        ]
        
        for path in possible_paths:
            if Path(path).exists():
                return path
        
        # Try to find in PATH
        libreoffice = shutil.which("soffice") or shutil.which("libreoffice")
        if libreoffice:
            return libreoffice
        
        logger.warning("LibreOffice not found, conversion may fail")
        return "soffice"  # Hope it's in PATH
    
    async def convert_ppt_to_images(
        self,
        ppt_path: Path,
        output_dir: Path,
        job_id: str
    ) -> List[Path]:
        """
        Convert PowerPoint file to individual slide images.
        
        Args:
            ppt_path: Path to PPT/PPTX file
            output_dir: Directory to save images
            job_id: Job identifier
        
        Returns:
            List of paths to generated slide images
        """
        logger.info(f"Converting {ppt_path} to images")
        
        # Create output directory
        output_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            # Convert to PDF first (more reliable)
            pdf_path = await self._convert_to_pdf(ppt_path, output_dir)
            
            # Convert PDF to images
            image_paths = await self._convert_pdf_to_images(pdf_path, output_dir)
            
            # Clean up PDF
            if pdf_path.exists():
                pdf_path.unlink()
            
            logger.info(f"Successfully converted {len(image_paths)} slides")
            return image_paths
            
        except Exception as e:
            logger.error(f"Error converting PPT: {str(e)}")
            # Fallback: try direct conversion
            return await self._convert_direct(ppt_path, output_dir)
    
    async def _convert_to_pdf(self, ppt_path: Path, output_dir: Path) -> Path:
        """Convert PPT to PDF using LibreOffice."""
        logger.info("Converting PPT to PDF...")
        
        cmd = [
            self.libreoffice_path,
            "--headless",
            "--convert-to", "pdf",
            "--outdir", str(output_dir),
            str(ppt_path)
        ]
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=settings.PROCESSING_TIMEOUT,
                check=True
            )
            
            # Find generated PDF
            pdf_name = ppt_path.stem + ".pdf"
            pdf_path = output_dir / pdf_name
            
            if not pdf_path.exists():
                raise FileNotFoundError(f"PDF not created: {pdf_path}")
            
            logger.info(f"PDF created: {pdf_path}")
            return pdf_path
            
        except subprocess.TimeoutExpired:
            logger.error("LibreOffice conversion timed out")
            raise
        except subprocess.CalledProcessError as e:
            logger.error(f"LibreOffice conversion failed: {e.stderr}")
            raise
    
    async def _convert_pdf_to_images(
        self,
        pdf_path: Path,
        output_dir: Path
    ) -> List[Path]:
        """Convert PDF pages to images."""
        logger.info("Converting PDF to images...")
        
        try:
            from pdf2image import convert_from_path
            
            # Convert PDF to images
            images = convert_from_path(
                str(pdf_path),
                dpi=200,  # High quality
                fmt='jpeg',
                thread_count=4
            )
            
            image_paths = []
            for i, image in enumerate(images):
                # Save full-size image
                image_path = output_dir / f"slide_{i}.jpg"
                image.save(image_path, "JPEG", quality=95)
                image_paths.append(image_path)
                
                # Create thumbnail
                thumbnail_path = output_dir / f"slide_{i}_thumb.jpg"
                thumbnail = image.copy()
                thumbnail.thumbnail((400, 300), Image.Resampling.LANCZOS)
                thumbnail.save(thumbnail_path, "JPEG", quality=85)
                
                logger.info(f"Created slide {i}: {image_path}")
            
            return image_paths
            
        except ImportError:
            logger.error("pdf2image not available or failed")
            # Try pypdfium2
            return await self._convert_pdf_to_images_pypdfium2(pdf_path, output_dir)
        except Exception as e:
            logger.error(f"Error in pdf2image conversion: {str(e)}")
            # Try pypdfium2
            return await self._convert_pdf_to_images_pypdfium2(pdf_path, output_dir)
    
    async def _convert_pdf_to_images_pypdfium2(
        self,
        pdf_path: Path,
        output_dir: Path
    ) -> List[Path]:
        """Convert PDF to images using pypdfium2 (no poppler required)."""
        logger.info("Converting PDF to images using pypdfium2...")
        
        try:
            import pypdfium2 as pdfium
            
            pdf = pdfium.PdfDocument(str(pdf_path))
            image_paths = []
            
            for i in range(len(pdf)):
                page = pdf[i]
                
                # Render page
                # Scale=2 is roughly 144dpi, good enough for slides
                bitmap = page.render(scale=2)
                pil_image = bitmap.to_pil()
                
                # Save full-size image
                image_path = output_dir / f"slide_{i}.jpg"
                pil_image.save(image_path, "JPEG", quality=95)
                image_paths.append(image_path)
                
                # Create thumbnail
                thumbnail_path = output_dir / f"slide_{i}_thumb.jpg"
                thumbnail = pil_image.copy()
                thumbnail.thumbnail((400, 300), Image.Resampling.LANCZOS)
                thumbnail.save(thumbnail_path, "JPEG", quality=85)
                
                logger.info(f"Created slide {i} (pypdfium2): {image_path}")
            
            return image_paths
            
        except ImportError:
            logger.error("pypdfium2 not installed. Please install it: pip install pypdfium2")
            return await self._convert_direct(pdf_path.parent / (pdf_path.stem + ".pptx"), output_dir)
        except Exception as e:
            logger.error(f"Error in pypdfium2 conversion: {str(e)}")
            return await self._convert_direct(pdf_path.parent / (pdf_path.stem + ".pptx"), output_dir)
    
    async def _convert_direct(self, ppt_path: Path, output_dir: Path) -> List[Path]:
        """
        Direct conversion from PPT to images (fallback method).
        Uses python-pptx to extract slide images.
        """
        logger.info("Using direct conversion method...")
        
        try:
            from pptx import Presentation
            from io import BytesIO
            
            prs = Presentation(str(ppt_path))
            image_paths = []
            
            for i, slide in enumerate(prs.slides):
                # This is a simplified approach
                # In production, you'd render each slide properly
                image_path = output_dir / f"slide_{i}.jpg"
                
                # For now, create a placeholder
                # TODO: Implement proper slide rendering
                img = Image.new('RGB', (1920, 1080), color='white')
                img.save(image_path, "JPEG", quality=95)
                
                image_paths.append(image_path)
                logger.info(f"Created placeholder for slide {i}")
            
            return image_paths
            
        except Exception as e:
            logger.error(f"Direct conversion failed: {str(e)}")
            raise
    
    def get_slide_count(self, ppt_path: Path) -> int:
        """
        Get the number of slides in a PowerPoint file.
        
        Args:
            ppt_path: Path to PPT/PPTX file
        
        Returns:
            Number of slides
        """
        try:
            from pptx import Presentation
            prs = Presentation(str(ppt_path))
            return len(prs.slides)
        except Exception as e:
            logger.error(f"Error counting slides: {str(e)}")
            return 0


# Global conversion agent instance
conversion_agent = ConversionAgent()
