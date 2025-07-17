"""
Specialized visualization result models.
"""

import os
import json
import logging
from typing import Dict, Any, Optional, List, Union
from datetime import datetime

from .base import VisualizationResult

logger = logging.getLogger(__name__)

class ImageVisualizationResult(VisualizationResult):
    """Result of an image-based visualization."""
    
    def __init__(self, 
                 file_path: str, 
                 format: str, 
                 visualization_type: str,
                 metadata: Optional[Dict[str, Any]] = None,
                 title: Optional[str] = None,
                 description: Optional[str] = None,
                 width: Optional[int] = None,
                 height: Optional[int] = None,
                 dpi: Optional[int] = None):
        """
        Initialize image visualization result.
        
        Args:
            file_path: Path to the visualization file
            format: Format of the visualization (png, jpg, svg, etc.)
            visualization_type: Type of visualization
            metadata: Additional metadata for the visualization
            title: Title of the visualization
            description: Description of the visualization
            width: Width of the image in pixels
            height: Height of the image in pixels
            dpi: DPI of the image
        """
        super().__init__(file_path, format, visualization_type, metadata, title, description)
        self.width = width
        self.height = height
        self.dpi = dpi
        
        # Try to get image dimensions if not provided
        if not (self.width and self.height) and self.exists():
            self._get_image_dimensions()
    
    def _get_image_dimensions(self):
        """Get image dimensions using PIL."""
        try:
            from PIL import Image
            with Image.open(self.file_path) as img:
                self.width, self.height = img.size
                # Try to get DPI
                if hasattr(img, 'info') and 'dpi' in img.info:
                    self.dpi = img.info['dpi'][0]
        except Exception as e:
            logger.warning(f"Failed to get image dimensions: {e}")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary."""
        result = super().to_dict()
        result.update({
            'width': self.width,
            'height': self.height,
            'dpi': self.dpi
        })
        return result
    
    @classmethod
    def from_dict(cls, result_dict: Dict[str, Any]) -> 'ImageVisualizationResult':
        """Create result from dictionary."""
        result = super().from_dict(result_dict)
        result.width = result_dict.get('width')
        result.height = result_dict.get('height')
        result.dpi = result_dict.get('dpi')
        return result
    
    def resize(self, width: int, height: int, output_path: Optional[str] = None) -> 'ImageVisualizationResult':
        """
        Resize the image to the specified dimensions.
        
        Args:
            width: New width in pixels
            height: New height in pixels
            output_path: Optional path to save the resized image
            
        Returns:
            A new ImageVisualizationResult for the resized image
        """
        try:
            from PIL import Image
            
            # Default output path
            if output_path is None:
                base_name, ext = os.path.splitext(self.file_path)
                output_path = f"{base_name}_resized{ext}"
            
            # Resize the image
            with Image.open(self.file_path) as img:
                resized = img.resize((width, height), Image.LANCZOS)
                resized.save(output_path)
            
            # Create a new result
            return ImageVisualizationResult(
                file_path=output_path,
                format=self.format,
                visualization_type=self.visualization_type,
                metadata=self.metadata,
                title=self.title,
                description=f"Resized version of {self.title}" if self.title else None,
                width=width,
                height=height,
                dpi=self.dpi
            )
        except Exception as e:
            logger.error(f"Failed to resize image: {e}")
            return self


class HtmlVisualizationResult(VisualizationResult):
    """Result of an HTML-based visualization."""
    
    def __init__(self, 
                 file_path: str, 
                 visualization_type: str,
                 metadata: Optional[Dict[str, Any]] = None,
                 title: Optional[str] = None,
                 description: Optional[str] = None,
                 dependencies: Optional[List[str]] = None,
                 is_interactive: bool = True):
        """
        Initialize HTML visualization result.
        
        Args:
            file_path: Path to the visualization file
            visualization_type: Type of visualization
            metadata: Additional metadata for the visualization
            title: Title of the visualization
            description: Description of the visualization
            dependencies: List of dependency files (JS, CSS, etc.)
            is_interactive: Whether the visualization is interactive
        """
        super().__init__(file_path, 'html', visualization_type, metadata, title, description)
        self.dependencies = dependencies or []
        self.is_interactive = is_interactive
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary."""
        result = super().to_dict()
        result.update({
            'dependencies': self.dependencies,
            'is_interactive': self.is_interactive
        })
        return result
    
    @classmethod
    def from_dict(cls, result_dict: Dict[str, Any]) -> 'HtmlVisualizationResult':
        """Create result from dictionary."""
        result = super().from_dict(result_dict)
        result.dependencies = result_dict.get('dependencies', [])
        result.is_interactive = result_dict.get('is_interactive', True)
        return result
    
    def get_dependency_paths(self) -> List[str]:
        """
        Get the full paths to all dependency files.
        
        Returns:
            List of full paths to dependency files
        """
        base_dir = os.path.dirname(self.file_path)
        return [os.path.join(base_dir, dep) for dep in self.dependencies]
    
    def bundle(self, output_path: Optional[str] = None) -> 'HtmlVisualizationResult':
        """
        Bundle the HTML file with all dependencies into a single HTML file.
        
        Args:
            output_path: Optional path to save the bundled HTML file
            
        Returns:
            A new HtmlVisualizationResult for the bundled HTML file
        """
        try:
            # Default output path
            if output_path is None:
                base_name, _ = os.path.splitext(self.file_path)
                output_path = f"{base_name}_bundled.html"
            
            # Read the HTML file
            with open(self.file_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            # Process each dependency
            for dep_path in self.get_dependency_paths():
                if not os.path.exists(dep_path):
                    logger.warning(f"Dependency file not found: {dep_path}")
                    continue
                
                # Get the file extension
                _, ext = os.path.splitext(dep_path)
                ext = ext.lower()
                
                # Read the dependency file
                with open(dep_path, 'r', encoding='utf-8') as f:
                    dep_content = f.read()
                
                # Embed the dependency based on its type
                if ext == '.js':
                    # Embed JavaScript
                    script_tag = f'<script src="{os.path.basename(dep_path)}"></script>'
                    script_embed = f'<script>\n{dep_content}\n</script>'
                    html_content = html_content.replace(script_tag, script_embed)
                elif ext == '.css':
                    # Embed CSS
                    link_tag = f'<link rel="stylesheet" href="{os.path.basename(dep_path)}">'
                    style_embed = f'<style>\n{dep_content}\n</style>'
                    html_content = html_content.replace(link_tag, style_embed)
            
            # Write the bundled HTML file
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            # Create a new result
            return HtmlVisualizationResult(
                file_path=output_path,
                visualization_type=self.visualization_type,
                metadata=self.metadata,
                title=self.title,
                description=f"Bundled version of {self.title}" if self.title else None,
                dependencies=[],  # No external dependencies in bundled version
                is_interactive=self.is_interactive
            )
        except Exception as e:
            logger.error(f"Failed to bundle HTML: {e}")
            return self


class DashboardVisualizationResult(HtmlVisualizationResult):
    """Result of a dashboard visualization."""
    
    def __init__(self, 
                 file_path: str,
                 metadata: Optional[Dict[str, Any]] = None,
                 title: Optional[str] = None,
                 description: Optional[str] = None,
                 dependencies: Optional[List[str]] = None,
                 is_interactive: bool = True,
                 component_results: Optional[List[VisualizationResult]] = None):
        """
        Initialize dashboard visualization result.
        
        Args:
            file_path: Path to the visualization file
            metadata: Additional metadata for the visualization
            title: Title of the visualization
            description: Description of the visualization
            dependencies: List of dependency files (JS, CSS, etc.)
            is_interactive: Whether the visualization is interactive
            component_results: List of component visualization results
        """
        super().__init__(
            file_path=file_path,
            visualization_type='dashboard',
            metadata=metadata,
            title=title or 'Novel Visualization Dashboard',
            description=description,
            dependencies=dependencies,
            is_interactive=is_interactive
        )
        self.component_results = component_results or []
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary."""
        result = super().to_dict()
        result['component_results'] = [comp.to_dict() for comp in self.component_results]
        return result
    
    @classmethod
    def from_dict(cls, result_dict: Dict[str, Any]) -> 'DashboardVisualizationResult':
        """Create result from dictionary."""
        # Create the base result
        result = super().from_dict(result_dict)
        
        # Add component results
        component_dicts = result_dict.get('component_results', [])
        for comp_dict in component_dicts:
            # Determine the appropriate result class based on format
            format = comp_dict.get('format', '')
            if format in ['html']:
                comp_result = HtmlVisualizationResult.from_dict(comp_dict)
            elif format in ['png', 'jpg', 'jpeg', 'svg']:
                comp_result = ImageVisualizationResult.from_dict(comp_dict)
            else:
                comp_result = VisualizationResult.from_dict(comp_dict)
            
            result.component_results.append(comp_result)
        
        return result
    
    def add_component(self, component: VisualizationResult) -> None:
        """
        Add a component visualization to the dashboard.
        
        Args:
            component: The component visualization result to add
        """
        self.component_results.append(component)
    
    def get_component_by_type(self, visualization_type: str) -> Optional[VisualizationResult]:
        """
        Get a component visualization by type.
        
        Args:
            visualization_type: The type of visualization to find
            
        Returns:
            The first matching visualization result, or None if not found
        """
        for component in self.component_results:
            if component.visualization_type == visualization_type:
                return component
        return None
    
    def get_components_by_type(self, visualization_type: str) -> List[VisualizationResult]:
        """
        Get all component visualizations of a specific type.
        
        Args:
            visualization_type: The type of visualization to find
            
        Returns:
            A list of matching visualization results
        """
        return [comp for comp in self.component_results if comp.visualization_type == visualization_type]
    
    def update_html_with_components(self) -> bool:
        """
        Update the HTML file to include references to all component visualizations.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Read the HTML file
            with open(self.file_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            # Create a placeholder replacement dictionary
            replacements = {}
            
            # Process each component
            for component in self.component_results:
                # Skip components that don't exist
                if not component.exists():
                    continue
                
                # Create a relative path to the component
                rel_path = os.path.relpath(
                    component.file_path, 
                    os.path.dirname(self.file_path)
                )
                
                # Create a placeholder key based on the visualization type
                placeholder = f"{{{{visualization:{component.visualization_type}}}}}"
                
                # Create the replacement HTML based on the component type
                if component.format in ['png', 'jpg', 'jpeg', 'svg']:
                    # Image component
                    replacement = f'<img src="{rel_path}" alt="{component.title}" class="visualization-image">'
                elif component.format == 'html':
                    # HTML component (iframe)
                    replacement = f'<iframe src="{rel_path}" title="{component.title}" class="visualization-frame"></iframe>'
                else:
                    # Unknown format, use a link
                    replacement = f'<a href="{rel_path}" target="_blank">{component.title}</a>'
                
                # Add to replacements dictionary
                if placeholder in html_content:
                    replacements[placeholder] = replacement
            
            # Apply all replacements
            for placeholder, replacement in replacements.items():
                html_content = html_content.replace(placeholder, replacement)
            
            # Write the updated HTML file
            with open(self.file_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            return True
        except Exception as e:
            logger.error(f"Failed to update HTML with components: {e}")
            return False