"""
Visualization module for novel structure, character relationships, and other novel elements.
This module provides tools to help users understand and manage their novel's structure and components.
"""

from .base import VisualizationOptions, VisualizationResult, DataProvider, BaseVisualizer, VisualizationError
from .novel_visualizer import NovelVisualizer
from .options import (
    NovelStructureOptions,
    CharacterRelationshipOptions,
    TimelineOptions,
    WorldMapOptions,
    CharacterArcOptions,
    ThemeAnalysisOptions,
    DashboardOptions
)
from .data_providers import (
    NovelStructureDataProvider,
    CharacterRelationshipDataProvider,
    TimelineDataProvider,
    WorldMapDataProvider,
    CharacterArcDataProvider,
    ThemeAnalysisDataProvider
)
from .results import (
    ImageVisualizationResult,
    HtmlVisualizationResult,
    DashboardVisualizationResult
)
from .results_utils import (
    save_result_metadata,
    load_result_from_metadata,
    copy_result_with_dependencies,
    batch_process_results,
    find_results_in_directory
)
from .visualizers import (
    NovelStructureVisualizer,
    CharacterRelationshipVisualizer,
    TimelineVisualizer,
    WorldMapVisualizer,
    CharacterArcVisualizer,
    ThemeAnalysisVisualizer
)
from .export import VisualizationExportService
from .sharing import VisualizationSharingService

__all__ = [
    # Base classes
    "VisualizationOptions",
    "VisualizationResult",
    "DataProvider",
    "BaseVisualizer",
    "VisualizationError",
    
    # Main visualizer
    "NovelVisualizer",
    
    # Options classes
    "NovelStructureOptions",
    "CharacterRelationshipOptions",
    "TimelineOptions",
    "WorldMapOptions",
    "CharacterArcOptions",
    "ThemeAnalysisOptions",
    "DashboardOptions",
    
    # Data providers
    "NovelStructureDataProvider",
    "CharacterRelationshipDataProvider",
    "TimelineDataProvider",
    "WorldMapDataProvider",
    "CharacterArcDataProvider",
    "ThemeAnalysisDataProvider",
    
    # Result models
    "ImageVisualizationResult",
    "HtmlVisualizationResult",
    "DashboardVisualizationResult",
    
    # Visualizers
    "NovelStructureVisualizer",
    "CharacterRelationshipVisualizer",
    "TimelineVisualizer",
    "WorldMapVisualizer",
    "CharacterArcVisualizer",
    "ThemeAnalysisVisualizer",
    
    # Export and sharing
    "VisualizationExportService",
    "VisualizationSharingService",
    
    # Result utilities
    "save_result_metadata",
    "load_result_from_metadata",
    "copy_result_with_dependencies",
    "batch_process_results",
    "find_results_in_directory",
]