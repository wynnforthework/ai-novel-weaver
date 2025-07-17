"""
Export service for visualizations.
"""

import os
import logging
import shutil
from typing import Dict, Any, Optional, List, Union
from datetime import datetime
from pathlib import Path

from .base import VisualizationError
from .results import VisualizationResult, ImageVisualizationResult, HtmlVisualizationResult

logger = logging.getLogger(__name__)

class VisualizationExportService:
    """Service for exporting visualizations to different formats."""
    
    def __init__(self, output_dir: Optional[str] = None):
        """
        Initialize the export service.
        
        Args:
            output_dir: Directory to save exported visualizations (optional)
        """
        # Set output directory
        if output_dir:
            self.output_dir = output_dir
        else:
            self.output_dir = os.path.join(os.getcwd(), 'exports')
        
        # Create output directory if it doesn't exist
        os.makedirs(self.output_dir, exist_ok=True)
    
    def export_to_png(self, result: VisualizationResult, dpi: int = 300) -> str:
        """
        Export a visualization to PNG format.
        
        Args:
            result: The visualization result to export
            dpi: DPI for the exported image
            
        Returns:
            Path to the exported file
        """
        if isinstance(result, ImageVisualizationResult):
            # For image results, we can directly convert or copy
            return self._export_image(result, 'png', dpi)
        elif isinstance(result, HtmlVisualizationResult):
            # For HTML results, we need to render to an image
            return self._export_html_to_image(result, 'png', dpi)
        else:
            raise VisualizationError(f"Cannot export {result.visualization_type} to PNG")
    
    def export_to_pdf(self, result: VisualizationResult) -> str:
        """
        Export a visualization to PDF format.
        
        Args:
            result: The visualization result to export
            
        Returns:
            Path to the exported file
        """
        if isinstance(result, ImageVisualizationResult):
            # For image results, we can convert to PDF
            return self._export_image(result, 'pdf')
        elif isinstance(result, HtmlVisualizationResult):
            # For HTML results, we need to render to PDF
            return self._export_html_to_pdf(result)
        else:
            raise VisualizationError(f"Cannot export {result.visualization_type} to PDF")
    
    def export_to_svg(self, result: VisualizationResult) -> str:
        """
        Export a visualization to SVG format.
        
        Args:
            result: The visualization result to export
            
        Returns:
            Path to the exported file
        """
        if isinstance(result, ImageVisualizationResult):
            # For image results, we can convert to SVG
            return self._export_image(result, 'svg')
        elif isinstance(result, HtmlVisualizationResult):
            # For HTML results, we need to render to SVG
            return self._export_html_to_svg(result)
        else:
            raise VisualizationError(f"Cannot export {result.visualization_type} to SVG")
    
    def batch_export(self, results: List[VisualizationResult], formats: List[str]) -> Dict[str, List[str]]:
        """
        Export multiple visualizations to multiple formats.
        
        Args:
            results: List of visualization results to export
            formats: List of formats to export to (png, pdf, svg)
            
        Returns:
            Dictionary mapping formats to lists of exported file paths
        """
        exports = {}
        
        for fmt in formats:
            exports[fmt] = []
            
            for result in results:
                try:
                    if fmt == 'png':
                        path = self.export_to_png(result)
                    elif fmt == 'pdf':
                        path = self.export_to_pdf(result)
                    elif fmt == 'svg':
                        path = self.export_to_svg(result)
                    else:
                        logger.warning(f"Unsupported export format: {fmt}")
                        continue
                    
                    exports[fmt].append(path)
                except Exception as e:
                    logger.error(f"Failed to export {result.visualization_type} to {fmt}: {e}")
        
        return exports
    
    def create_export_package(self, results: List[VisualizationResult], formats: List[str]) -> str:
        """
        Create a zip package with exported visualizations.
        
        Args:
            results: List of visualization results to export
            formats: List of formats to export to (png, pdf, svg)
            
        Returns:
            Path to the zip file
        """
        import zipfile
        
        # Create a temporary directory for exports
        import tempfile
        with tempfile.TemporaryDirectory() as temp_dir:
            # Export all visualizations
            exports = {}
            for fmt in formats:
                exports[fmt] = []
                
                for result in results:
                    try:
                        if fmt == 'png':
                            path = self.export_to_png(result)
                        elif fmt == 'pdf':
                            path = self.export_to_pdf(result)
                        elif fmt == 'svg':
                            path = self.export_to_svg(result)
                        else:
                            logger.warning(f"Unsupported export format: {fmt}")
                            continue
                        
                        # Copy to temp directory
                        dest_path = os.path.join(temp_dir, os.path.basename(path))
                        shutil.copy2(path, dest_path)
                        exports[fmt].append(dest_path)
                    except Exception as e:
                        logger.error(f"Failed to export {result.visualization_type} to {fmt}: {e}")
            
            # Create zip file
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            zip_path = os.path.join(self.output_dir, f'visualizations_export_{timestamp}.zip')
            
            with zipfile.ZipFile(zip_path, 'w') as zipf:
                for fmt, paths in exports.items():
                    for path in paths:
                        zipf.write(path, os.path.join(fmt, os.path.basename(path)))
            
            return zip_path
    
    def _export_image(self, result: ImageVisualizationResult, format: str, dpi: Optional[int] = None) -> str:
        """
        Export an image visualization to the specified format.
        
        Args:
            result: The image visualization result to export
            format: The format to export to (png, pdf, svg)
            dpi: DPI for the exported image (optional)
            
        Returns:
            Path to the exported file
        """
        try:
            from PIL import Image
            
            # Create output path
            output_path = os.path.join(
                self.output_dir, 
                f"{result.visualization_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{format}"
            )
            
            # If the source is already in the target format, just copy it
            if result.format == format:
                shutil.copy2(result.file_path, output_path)
                return output_path
            
            # Convert the image
            with Image.open(result.file_path) as img:
                if dpi:
                    img.save(output_path, format=format.upper(), dpi=(dpi, dpi))
                else:
                    img.save(output_path, format=format.upper())
            
            return output_path
        except Exception as e:
            raise VisualizationError(f"Failed to export image to {format}: {e}")
    
    def _export_html_to_image(self, result: HtmlVisualizationResult, format: str, dpi: int = 300) -> str:
        """
        Export an HTML visualization to an image format.
        
        Args:
            result: The HTML visualization result to export
            format: The format to export to (png, pdf, svg)
            dpi: DPI for the exported image
            
        Returns:
            Path to the exported file
        """
        try:
            # Create output path
            output_path = os.path.join(
                self.output_dir, 
                f"{result.visualization_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{format}"
            )
            
            # Use a headless browser to render the HTML to an image
            try:
                import imgkit
                imgkit.from_file(result.file_path, output_path, options={'format': format, 'quality': 100, 'dpi': dpi})
                return output_path
            except ImportError:
                # Fall back to selenium if imgkit is not available
                from selenium import webdriver
                from selenium.webdriver.chrome.options import Options
                
                chrome_options = Options()
                chrome_options.add_argument("--headless")
                chrome_options.add_argument("--disable-gpu")
                chrome_options.add_argument("--no-sandbox")
                chrome_options.add_argument("--disable-dev-shm-usage")
                
                driver = webdriver.Chrome(options=chrome_options)
                driver.get(f"file://{os.path.abspath(result.file_path)}")
                driver.set_window_size(1200, 800)  # Set a reasonable size
                
                # Wait for any JavaScript to load
                import time
                time.sleep(2)
                
                driver.save_screenshot(output_path)
                driver.quit()
                
                return output_path
        except Exception as e:
            raise VisualizationError(f"Failed to export HTML to {format}: {e}")
    
    def _export_html_to_pdf(self, result: HtmlVisualizationResult) -> str:
        """
        Export an HTML visualization to PDF format.
        
        Args:
            result: The HTML visualization result to export
            
        Returns:
            Path to the exported file
        """
        try:
            # Create output path
            output_path = os.path.join(
                self.output_dir, 
                f"{result.visualization_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            )
            
            # Use a PDF converter to convert HTML to PDF
            try:
                import pdfkit
                pdfkit.from_file(result.file_path, output_path)
                return output_path
            except ImportError:
                # Fall back to weasyprint if pdfkit is not available
                from weasyprint import HTML
                HTML(result.file_path).write_pdf(output_path)
                return output_path
        except Exception as e:
            raise VisualizationError(f"Failed to export HTML to PDF: {e}")
    
    def _export_html_to_svg(self, result: HtmlVisualizationResult) -> str:
        """
        Export an HTML visualization to SVG format.
        
        Args:
            result: The HTML visualization result to export
            
        Returns:
            Path to the exported file
        """
        try:
            # Create output path
            output_path = os.path.join(
                self.output_dir, 
                f"{result.visualization_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.svg"
            )
            
            # Use a headless browser to render the HTML to SVG
            try:
                from selenium import webdriver
                from selenium.webdriver.chrome.options import Options
                
                chrome_options = Options()
                chrome_options.add_argument("--headless")
                chrome_options.add_argument("--disable-gpu")
                chrome_options.add_argument("--no-sandbox")
                chrome_options.add_argument("--disable-dev-shm-usage")
                
                driver = webdriver.Chrome(options=chrome_options)
                driver.get(f"file://{os.path.abspath(result.file_path)}")
                
                # Execute JavaScript to get SVG content
                svg_content = driver.execute_script("""
                    const svg = document.querySelector('svg');
                    if (svg) {
                        return svg.outerHTML;
                    } else {
                        return null;
                    }
                """)
                
                driver.quit()
                
                if svg_content:
                    with open(output_path, 'w', encoding='utf-8') as f:
                        f.write(svg_content)
                    return output_path
                else:
                    raise VisualizationError("No SVG content found in HTML")
            except Exception as e:
                # Fall back to converting to PNG first, then to SVG
                png_path = self._export_html_to_image(result, 'png')
                
                # Convert PNG to SVG
                from PIL import Image
                import potrace
                import numpy as np
                
                # Load the PNG image
                img = Image.open(png_path).convert('L')
                img_data = np.array(img)
                
                # Trace the bitmap
                bitmap = potrace.Bitmap(img_data)
                bitmap.trace()
                
                # Save as SVG
                with open(output_path, 'w') as f:
                    f.write(bitmap.svg())
                
                return output_path
        except Exception as e:
            raise VisualizationError(f"Failed to export HTML to SVG: {e}")
