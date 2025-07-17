"""
Base classes and interfaces for the visualization module.
"""

import os
import logging
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict, Any, Optional, List, Union

logger = logging.getLogger(__name__)

class VisualizationOptions:
    """Base class for visualization options."""
    
    def __init__(self, **kwargs):
        """Initialize visualization options with default values."""
        self.width: int = kwargs.get('width', 800)
        self.height: int = kwargs.get('height', 600)
        self.theme: str = kwargs.get('theme', 'default')
        self.interactive: bool = kwargs.get('interactive', True)
        self.output_format: str = kwargs.get('output_format', 'png')
        self.dpi: int = kwargs.get('dpi', 100)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert options to dictionary."""
        return {
            'width': self.width,
            'height': self.height,
            'theme': self.theme,
            'interactive': self.interactive,
            'output_format': self.output_format,
            'dpi': self.dpi
        }
    
    @classmethod
    def from_dict(cls, options_dict: Dict[str, Any]) -> 'VisualizationOptions':
        """Create options from dictionary."""
        return cls(**options_dict)


class VisualizationResult:
    """Result of a visualization operation."""
    
    def __init__(self, 
                 file_path: str, 
                 format: str, 
                 visualization_type: str,
                 metadata: Optional[Dict[str, Any]] = None,
                 title: Optional[str] = None,
                 description: Optional[str] = None):
        """
        Initialize visualization result.
        
        Args:
            file_path: Path to the visualization file
            format: Format of the visualization (png, svg, html, etc.)
            visualization_type: Type of visualization (novel_structure, character_relationships, etc.)
            metadata: Additional metadata for the visualization
            title: Title of the visualization
            description: Description of the visualization
        """
        self.file_path = file_path
        self.format = format
        self.visualization_type = visualization_type
        self.creation_time = datetime.now()
        self.metadata = metadata or {}
        self.title = title or self._generate_title()
        self.description = description
        self.file_size = self._get_file_size()
        self.url = self._generate_url()
    
    def _generate_title(self) -> str:
        """Generate a title based on the visualization type."""
        type_titles = {
            'novel_structure': 'Novel Structure',
            'character_relationships': 'Character Relationships',
            'timeline': 'Story Timeline',
            'world_map': 'World Map',
            'character_arcs': 'Character Arcs',
            'theme_analysis': 'Theme Analysis',
            'dashboard': 'Visualization Dashboard'
        }
        return type_titles.get(self.visualization_type, 'Visualization')
    
    def _get_file_size(self) -> Optional[int]:
        """Get the file size in bytes."""
        try:
            if os.path.exists(self.file_path):
                return os.path.getsize(self.file_path)
        except Exception:
            pass
        return None
    
    def _generate_url(self) -> Optional[str]:
        """Generate a URL for the visualization."""
        # This would be replaced with actual URL generation logic in a web application
        try:
            return f"/visualizations/{os.path.basename(os.path.dirname(self.file_path))}/{os.path.basename(self.file_path)}"
        except Exception:
            return None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary."""
        return {
            'file_path': self.file_path,
            'format': self.format,
            'visualization_type': self.visualization_type,
            'creation_time': self.creation_time.isoformat(),
            'metadata': self.metadata,
            'title': self.title,
            'description': self.description,
            'file_size': self.file_size,
            'url': self.url
        }
    
    @classmethod
    def from_dict(cls, result_dict: Dict[str, Any]) -> 'VisualizationResult':
        """Create result from dictionary."""
        result = cls(
            file_path=result_dict['file_path'],
            format=result_dict['format'],
            visualization_type=result_dict['visualization_type'],
            metadata=result_dict.get('metadata', {}),
            title=result_dict.get('title'),
            description=result_dict.get('description')
        )
        if 'creation_time' in result_dict:
            result.creation_time = datetime.fromisoformat(result_dict['creation_time'])
        if 'file_size' in result_dict:
            result.file_size = result_dict['file_size']
        if 'url' in result_dict:
            result.url = result_dict['url']
        return result
    
    def exists(self) -> bool:
        """Check if the visualization file exists."""
        return os.path.exists(self.file_path)
    
    def get_age(self) -> float:
        """Get the age of the visualization in seconds."""
        return (datetime.now() - self.creation_time).total_seconds()
    
    def is_recent(self, max_age_seconds: float = 3600) -> bool:
        """Check if the visualization is recent."""
        return self.get_age() < max_age_seconds
    
    def get_file_content(self) -> Optional[bytes]:
        """Get the content of the visualization file."""
        try:
            if self.exists():
                with open(self.file_path, 'rb') as f:
                    return f.read()
        except Exception:
            pass
        return None
    
    def copy_to(self, destination: str) -> bool:
        """
        Copy the visualization file to a new location.
        
        Args:
            destination: Destination path
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if self.exists():
                import shutil
                shutil.copy2(self.file_path, destination)
                return True
        except Exception:
            pass
        return False


class DataProvider(ABC):
    """Abstract base class for data providers."""
    
    def __init__(self, novel_id: int):
        """Initialize data provider."""
        self.novel_id = novel_id
        self._cache = {}
    
    @abstractmethod
    def get_data(self, **kwargs) -> Dict[str, Any]:
        """Get data for visualization."""
        pass
    
    def clear_cache(self) -> None:
        """Clear the data cache."""
        self._cache = {}
    
    def _cache_key(self, **kwargs) -> str:
        """Generate a cache key from kwargs."""
        key_parts = [f"{k}={v}" for k, v in sorted(kwargs.items())]
        return f"novel_{self.novel_id}_{','.join(key_parts)}"
    
    def get_cached_data(self, **kwargs) -> Optional[Dict[str, Any]]:
        """Get data from cache if available."""
        cache_key = self._cache_key(**kwargs)
        return self._cache.get(cache_key)
    
    def cache_data(self, data: Dict[str, Any], **kwargs) -> None:
        """Cache data for future use."""
        cache_key = self._cache_key(**kwargs)
        self._cache[cache_key] = data


class BaseVisualizer(ABC):
    """Abstract base class for visualizers."""
    
    def __init__(self, data_provider: DataProvider):
        """Initialize visualizer with a data provider."""
        self.data_provider = data_provider
    
    @abstractmethod
    def render(self, options: Optional[VisualizationOptions] = None) -> Any:
        """Render the visualization."""
        pass
    
    @abstractmethod
    def save(self, path: str, options: Optional[VisualizationOptions] = None) -> VisualizationResult:
        """Save the visualization to a file."""
        pass
    
    def _ensure_directory_exists(self, path: str) -> None:
        """Ensure the directory for the given path exists."""
        directory = os.path.dirname(path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)
    
    def _get_default_options(self) -> VisualizationOptions:
        """Get default visualization options."""
        return VisualizationOptions()


class VisualizationError(Exception):
    """Exception raised for errors in the visualization process."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        """Initialize visualization error."""
        self.message = message
        self.details = details or {}
        super().__init__(self.message)