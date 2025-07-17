"""
Visualization options classes for different visualization types.
"""

import logging
from typing import Dict, Any, Optional, List, Union, Set
from .base import VisualizationOptions

logger = logging.getLogger(__name__)

class OptionValidationError(Exception):
    """Exception raised for errors in option validation."""
    pass

class ValidatedVisualizationOptions(VisualizationOptions):
    """Base class for visualization options with validation."""
    
    # Define valid values for common options
    VALID_THEMES = {'default', 'light', 'dark', 'colorful', 'monochrome', 'print'}
    VALID_OUTPUT_FORMATS = {'png', 'jpg', 'svg', 'pdf', 'html'}
    
    def __init__(self, **kwargs):
        """Initialize with validation."""
        super().__init__(**kwargs)
        self.validate()
    
    def validate(self):
        """Validate option values."""
        self._validate_dimensions()
        self._validate_theme()
        self._validate_output_format()
        self._validate_dpi()
    
    def _validate_dimensions(self):
        """Validate width and height."""
        if not isinstance(self.width, int) or self.width <= 0:
            raise OptionValidationError(f"Width must be a positive integer, got {self.width}")
        if not isinstance(self.height, int) or self.height <= 0:
            raise OptionValidationError(f"Height must be a positive integer, got {self.height}")
        
        # Check for reasonable dimensions
        if self.width > 10000 or self.height > 10000:
            logger.warning(f"Very large dimensions specified: {self.width}x{self.height}")
    
    def _validate_theme(self):
        """Validate theme."""
        if self.theme not in self.VALID_THEMES:
            logger.warning(f"Unknown theme: {self.theme}. Using default theme.")
            self.theme = 'default'
    
    def _validate_output_format(self):
        """Validate output format."""
        if self.output_format not in self.VALID_OUTPUT_FORMATS:
            logger.warning(f"Unsupported output format: {self.output_format}. Using png.")
            self.output_format = 'png'
    
    def _validate_dpi(self):
        """Validate DPI."""
        if not isinstance(self.dpi, int) or self.dpi <= 0:
            raise OptionValidationError(f"DPI must be a positive integer, got {self.dpi}")
        
        # Check for reasonable DPI
        if self.dpi > 1200:
            logger.warning(f"Very high DPI specified: {self.dpi}")
    
    def _validate_option(self, option_name: str, valid_values: Set, default_value: Any = None):
        """
        Validate an option against a set of valid values.
        
        Args:
            option_name: The name of the option to validate
            valid_values: A set of valid values for the option
            default_value: The default value to use if the option is invalid
        """
        value = getattr(self, option_name, None)
        if value is not None and value not in valid_values:
            if default_value is not None:
                logger.warning(f"Invalid value for {option_name}: {value}. Using default: {default_value}")
                setattr(self, option_name, default_value)
            else:
                raise OptionValidationError(f"Invalid value for {option_name}: {value}. Valid values: {valid_values}")
    
    def _validate_boolean(self, option_name: str):
        """
        Validate that an option is a boolean.
        
        Args:
            option_name: The name of the option to validate
        """
        value = getattr(self, option_name, None)
        if value is not None and not isinstance(value, bool):
            logger.warning(f"{option_name} should be a boolean, got {type(value)}. Converting to boolean.")
            setattr(self, option_name, bool(value))

class NovelStructureOptions(ValidatedVisualizationOptions):
    """Options for novel structure visualization."""
    
    def __init__(self, **kwargs):
        """Initialize novel structure visualization options."""
        self.show_word_count: bool = kwargs.get('show_word_count', True)
        self.show_status: bool = kwargs.get('show_status', True)
        self.expand_chapters: bool = kwargs.get('expand_chapters', False)
        super().__init__(**kwargs)
    
    def validate(self):
        """Validate option values."""
        super().validate()
        self._validate_boolean('show_word_count')
        self._validate_boolean('show_status')
        self._validate_boolean('expand_chapters')
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert options to dictionary."""
        result = super().to_dict()
        result.update({
            'show_word_count': self.show_word_count,
            'show_status': self.show_status,
            'expand_chapters': self.expand_chapters
        })
        return result
    
    @classmethod
    def from_dict(cls, options_dict: Dict[str, Any]) -> 'NovelStructureOptions':
        """Create options from dictionary."""
        return cls(**options_dict)


class CharacterRelationshipOptions(ValidatedVisualizationOptions):
    """Options for character relationship visualization."""
    
    # Valid layout algorithms for character relationship visualization
    VALID_LAYOUT_ALGORITHMS = {'spring', 'circular', 'kamada_kawai', 'spectral', 'shell', 'spiral'}
    
    def __init__(self, **kwargs):
        """Initialize character relationship visualization options."""
        self.show_labels: bool = kwargs.get('show_labels', True)
        self.filter_relationship_types: Optional[List[str]] = kwargs.get('filter_relationship_types')
        self.filter_characters: Optional[List[str]] = kwargs.get('filter_characters')
        self.layout_algorithm: str = kwargs.get('layout_algorithm', 'spring')
        super().__init__(**kwargs)
    
    def validate(self):
        """Validate option values."""
        super().validate()
        self._validate_boolean('show_labels')
        self._validate_layout_algorithm()
        self._validate_filter_lists()
    
    def _validate_layout_algorithm(self):
        """Validate layout algorithm."""
        self._validate_option('layout_algorithm', self.VALID_LAYOUT_ALGORITHMS, 'spring')
    
    def _validate_filter_lists(self):
        """Validate filter lists."""
        if self.filter_relationship_types is not None:
            if not isinstance(self.filter_relationship_types, list):
                logger.warning("filter_relationship_types should be a list, converting.")
                try:
                    self.filter_relationship_types = list(self.filter_relationship_types)
                except:
                    logger.warning("Could not convert filter_relationship_types to list. Setting to None.")
                    self.filter_relationship_types = None
        
        if self.filter_characters is not None:
            if not isinstance(self.filter_characters, list):
                logger.warning("filter_characters should be a list, converting.")
                try:
                    self.filter_characters = list(self.filter_characters)
                except:
                    logger.warning("Could not convert filter_characters to list. Setting to None.")
                    self.filter_characters = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert options to dictionary."""
        result = super().to_dict()
        result.update({
            'show_labels': self.show_labels,
            'filter_relationship_types': self.filter_relationship_types,
            'filter_characters': self.filter_characters,
            'layout_algorithm': self.layout_algorithm
        })
        return result
    
    @classmethod
    def from_dict(cls, options_dict: Dict[str, Any]) -> 'CharacterRelationshipOptions':
        """Create options from dictionary."""
        return cls(**options_dict)


class TimelineOptions(ValidatedVisualizationOptions):
    """Options for timeline visualization."""
    
    # Valid time units for timeline visualization
    VALID_TIME_UNITS = {'chapter', 'day', 'week', 'month', 'year'}
    
    def __init__(self, **kwargs):
        """Initialize timeline visualization options."""
        self.show_chapter_boundaries: bool = kwargs.get('show_chapter_boundaries', True)
        self.highlight_flashbacks: bool = kwargs.get('highlight_flashbacks', True)
        self.zoom_level: int = kwargs.get('zoom_level', 1)
        self.time_unit: str = kwargs.get('time_unit', 'chapter')  # chapter, day, week, month, year
        super().__init__(**kwargs)
    
    def validate(self):
        """Validate option values."""
        super().validate()
        self._validate_boolean('show_chapter_boundaries')
        self._validate_boolean('highlight_flashbacks')
        self._validate_zoom_level()
        self._validate_time_unit()
    
    def _validate_zoom_level(self):
        """Validate zoom level."""
        if not isinstance(self.zoom_level, int):
            logger.warning(f"zoom_level should be an integer, got {type(self.zoom_level)}. Converting to integer.")
            try:
                self.zoom_level = int(self.zoom_level)
            except:
                logger.warning("Could not convert zoom_level to integer. Setting to default (1).")
                self.zoom_level = 1
        
        if self.zoom_level < 1:
            logger.warning(f"zoom_level should be at least 1, got {self.zoom_level}. Setting to 1.")
            self.zoom_level = 1
        elif self.zoom_level > 10:
            logger.warning(f"Very high zoom level specified: {self.zoom_level}")
    
    def _validate_time_unit(self):
        """Validate time unit."""
        self._validate_option('time_unit', self.VALID_TIME_UNITS, 'chapter')
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert options to dictionary."""
        result = super().to_dict()
        result.update({
            'show_chapter_boundaries': self.show_chapter_boundaries,
            'highlight_flashbacks': self.highlight_flashbacks,
            'zoom_level': self.zoom_level,
            'time_unit': self.time_unit
        })
        return result
    
    @classmethod
    def from_dict(cls, options_dict: Dict[str, Any]) -> 'TimelineOptions':
        """Create options from dictionary."""
        return cls(**options_dict)


class WorldMapOptions(ValidatedVisualizationOptions):
    """Options for world map visualization."""
    
    def __init__(self, **kwargs):
        """Initialize world map visualization options."""
        self.background_image: Optional[str] = kwargs.get('background_image')
        self.show_locations: bool = kwargs.get('show_locations', True)
        self.show_paths: bool = kwargs.get('show_paths', True)
        self.show_regions: bool = kwargs.get('show_regions', True)
        super().__init__(**kwargs)
    
    def validate(self):
        """Validate option values."""
        super().validate()
        self._validate_boolean('show_locations')
        self._validate_boolean('show_paths')
        self._validate_boolean('show_regions')
        self._validate_background_image()
    
    def _validate_background_image(self):
        """Validate background image path."""
        if self.background_image is not None:
            if not isinstance(self.background_image, str):
                logger.warning("background_image should be a string path, setting to None.")
                self.background_image = None
            elif self.background_image and not (
                self.background_image.lower().endswith('.png') or
                self.background_image.lower().endswith('.jpg') or
                self.background_image.lower().endswith('.jpeg') or
                self.background_image.lower().endswith('.svg')
            ):
                logger.warning(f"background_image has unsupported format: {self.background_image}")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert options to dictionary."""
        result = super().to_dict()
        result.update({
            'background_image': self.background_image,
            'show_locations': self.show_locations,
            'show_paths': self.show_paths,
            'show_regions': self.show_regions
        })
        return result
    
    @classmethod
    def from_dict(cls, options_dict: Dict[str, Any]) -> 'WorldMapOptions':
        """Create options from dictionary."""
        return cls(**options_dict)


class CharacterArcOptions(ValidatedVisualizationOptions):
    """Options for character arc visualization."""
    
    # Default metrics for character arc visualization
    DEFAULT_METRICS = ['emotional_state', 'power', 'morality']
    
    def __init__(self, **kwargs):
        """Initialize character arc visualization options."""
        self.metrics: List[str] = kwargs.get('metrics', self.DEFAULT_METRICS.copy())
        self.characters: Optional[List[str]] = kwargs.get('characters')
        self.show_chapter_markers: bool = kwargs.get('show_chapter_markers', True)
        self.normalize_values: bool = kwargs.get('normalize_values', True)
        super().__init__(**kwargs)
    
    def validate(self):
        """Validate option values."""
        super().validate()
        self._validate_boolean('show_chapter_markers')
        self._validate_boolean('normalize_values')
        self._validate_metrics()
        self._validate_characters()
    
    def _validate_metrics(self):
        """Validate metrics list."""
        if not isinstance(self.metrics, list):
            logger.warning("metrics should be a list, converting.")
            try:
                self.metrics = list(self.metrics)
            except:
                logger.warning("Could not convert metrics to list. Setting to default metrics.")
                self.metrics = self.DEFAULT_METRICS.copy()
        
        if not self.metrics:
            logger.warning("metrics list is empty. Setting to default metrics.")
            self.metrics = self.DEFAULT_METRICS.copy()
    
    def _validate_characters(self):
        """Validate characters list."""
        if self.characters is not None:
            if not isinstance(self.characters, list):
                logger.warning("characters should be a list, converting.")
                try:
                    self.characters = list(self.characters)
                except:
                    logger.warning("Could not convert characters to list. Setting to None.")
                    self.characters = None
            
            if self.characters is not None and not self.characters:
                logger.warning("characters list is empty. Setting to None.")
                self.characters = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert options to dictionary."""
        result = super().to_dict()
        result.update({
            'metrics': self.metrics,
            'characters': self.characters,
            'show_chapter_markers': self.show_chapter_markers,
            'normalize_values': self.normalize_values
        })
        return result
    
    @classmethod
    def from_dict(cls, options_dict: Dict[str, Any]) -> 'CharacterArcOptions':
        """Create options from dictionary."""
        return cls(**options_dict)


class ThemeAnalysisOptions(ValidatedVisualizationOptions):
    """Options for theme analysis visualization."""
    
    # Valid visualization types for theme analysis
    VALID_VIZ_TYPES = {'radar', 'heatmap', 'bar', 'bubble', 'network'}
    
    def __init__(self, **kwargs):
        """Initialize theme analysis visualization options."""
        self.visualization_type: str = kwargs.get('visualization_type', 'radar')  # radar, heatmap, bar
        self.themes: Optional[List[str]] = kwargs.get('themes')
        self.show_intensity: bool = kwargs.get('show_intensity', True)
        self.normalize_values: bool = kwargs.get('normalize_values', True)
        super().__init__(**kwargs)
    
    def validate(self):
        """Validate option values."""
        super().validate()
        self._validate_boolean('show_intensity')
        self._validate_boolean('normalize_values')
        self._validate_visualization_type()
        self._validate_themes()
    
    def _validate_visualization_type(self):
        """Validate visualization type."""
        self._validate_option('visualization_type', self.VALID_VIZ_TYPES, 'radar')
    
    def _validate_themes(self):
        """Validate themes list."""
        if self.themes is not None:
            if not isinstance(self.themes, list):
                logger.warning("themes should be a list, converting.")
                try:
                    self.themes = list(self.themes)
                except:
                    logger.warning("Could not convert themes to list. Setting to None.")
                    self.themes = None
            
            if self.themes is not None and not self.themes:
                logger.warning("themes list is empty. Setting to None.")
                self.themes = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert options to dictionary."""
        result = super().to_dict()
        result.update({
            'visualization_type': self.visualization_type,
            'themes': self.themes,
            'show_intensity': self.show_intensity,
            'normalize_values': self.normalize_values
        })
        return result
    
    @classmethod
    def from_dict(cls, options_dict: Dict[str, Any]) -> 'ThemeAnalysisOptions':
        """Create options from dictionary."""
        return cls(**options_dict)


class DashboardOptions(ValidatedVisualizationOptions):
    """Options for visualization dashboard."""
    
    # Valid layout types for dashboard
    VALID_LAYOUTS = {'grid', 'tabs', 'flow', 'masonry', 'carousel'}
    
    # Valid visualization types
    VALID_VISUALIZATIONS = {
        'novel_structure', 
        'character_relationships', 
        'timeline', 
        'world_map', 
        'character_arcs', 
        'theme_analysis'
    }
    
    # Default visualizations to include
    DEFAULT_VISUALIZATIONS = [
        'novel_structure', 
        'character_relationships', 
        'timeline', 
        'world_map', 
        'character_arcs', 
        'theme_analysis'
    ]
    
    def __init__(self, **kwargs):
        """Initialize dashboard visualization options."""
        self.layout: str = kwargs.get('layout', 'grid')  # grid, tabs, flow
        self.visualizations: List[str] = kwargs.get('visualizations', self.DEFAULT_VISUALIZATIONS.copy())
        self.refresh_interval: Optional[int] = kwargs.get('refresh_interval')  # in seconds, None for no auto-refresh
        super().__init__(**kwargs)
    
    def validate(self):
        """Validate option values."""
        super().validate()
        self._validate_layout()
        self._validate_visualizations()
        self._validate_refresh_interval()
    
    def _validate_layout(self):
        """Validate layout type."""
        self._validate_option('layout', self.VALID_LAYOUTS, 'grid')
    
    def _validate_visualizations(self):
        """Validate visualizations list."""
        if not isinstance(self.visualizations, list):
            logger.warning("visualizations should be a list, converting.")
            try:
                self.visualizations = list(self.visualizations)
            except:
                logger.warning("Could not convert visualizations to list. Setting to default visualizations.")
                self.visualizations = self.DEFAULT_VISUALIZATIONS.copy()
        
        if not self.visualizations:
            logger.warning("visualizations list is empty. Setting to default visualizations.")
            self.visualizations = self.DEFAULT_VISUALIZATIONS.copy()
        
        # Filter out invalid visualization types
        valid_visualizations = []
        for viz in self.visualizations:
            if viz in self.VALID_VISUALIZATIONS:
                valid_visualizations.append(viz)
            else:
                logger.warning(f"Invalid visualization type: {viz}. Skipping.")
        
        if not valid_visualizations:
            logger.warning("No valid visualization types specified. Setting to default visualizations.")
            self.visualizations = self.DEFAULT_VISUALIZATIONS.copy()
        else:
            self.visualizations = valid_visualizations
    
    def _validate_refresh_interval(self):
        """Validate refresh interval."""
        if self.refresh_interval is not None:
            if not isinstance(self.refresh_interval, int):
                logger.warning(f"refresh_interval should be an integer, got {type(self.refresh_interval)}. Converting to integer.")
                try:
                    self.refresh_interval = int(self.refresh_interval)
                except:
                    logger.warning("Could not convert refresh_interval to integer. Setting to None.")
                    self.refresh_interval = None
            
            if self.refresh_interval is not None:
                if self.refresh_interval < 0:
                    logger.warning(f"refresh_interval should be non-negative, got {self.refresh_interval}. Setting to None.")
                    self.refresh_interval = None
                elif self.refresh_interval < 5:
                    logger.warning(f"Very short refresh interval specified: {self.refresh_interval} seconds. This may cause performance issues.")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert options to dictionary."""
        result = super().to_dict()
        result.update({
            'layout': self.layout,
            'visualizations': self.visualizations,
            'refresh_interval': self.refresh_interval
        })
        return result
    
    @classmethod
    def from_dict(cls, options_dict: Dict[str, Any]) -> 'DashboardOptions':
        """Create options from dictionary."""
        return cls(**options_dict)