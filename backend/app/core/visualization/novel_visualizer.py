"""
Novel Visualizer - Main entry point for the visualization system.
Provides methods to generate different types of visualizations for a novel.
"""

import os
import json
import logging
import traceback
from typing import Dict, Any, Optional, List, Union, Type
from datetime import datetime
from pathlib import Path

from .base import (
    VisualizationOptions, 
    VisualizationResult, 
    VisualizationError,
    DataProvider,
    BaseVisualizer
)
from .options import (
    NovelStructureOptions,
    CharacterRelationshipOptions,
    TimelineOptions,
    WorldMapOptions,
    CharacterArcOptions,
    ThemeAnalysisOptions,
    DashboardOptions
)
from .export import VisualizationExportService
from .sharing import VisualizationSharingService

logger = logging.getLogger(__name__)

class NovelVisualizer:
    """
    Novel Visualizer - Main entry point for the visualization system.
    Provides methods to generate different types of visualizations for a novel.
    """
    
    def __init__(self, novel_id: int, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the visualizer for a specific novel.
        
        Args:
            novel_id: The ID of the novel to visualize
            config: Optional configuration dictionary
        """
        self.novel_id = novel_id
        self.config = config or {}
        self.output_dir = self._create_output_directory()
        self.results_history = []
        self._setup_logging()
        logger.info(f"Initialized NovelVisualizer for novel {novel_id}")
    
    def _setup_logging(self):
        """Set up logging for the visualizer."""
        log_level = self.config.get('log_level', logging.INFO)
        log_file = self.config.get('log_file')
        
        if log_file:
            log_path = os.path.join(self.output_dir, log_file)
            handler = logging.FileHandler(log_path)
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        logger.setLevel(log_level)
    
    def _create_output_directory(self) -> str:
        """
        Create the output directory for visualizations.
        
        Returns:
            The path to the output directory
        """
        # Get base directory from config or use default
        base_dir = self.config.get('output_base_dir')
        if not base_dir:
            base_dir = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'visualizations')
        
        # Create a directory structure like visualizations/novel_{id}/{timestamp}
        novel_dir = os.path.join(base_dir, f'novel_{self.novel_id}')
        
        # Use custom session name if provided, otherwise use timestamp
        session_name = self.config.get('session_name')
        if not session_name:
            session_name = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        output_dir = os.path.join(novel_dir, session_name)
        
        # Create directory and metadata file
        os.makedirs(output_dir, exist_ok=True)
        self._create_metadata_file(output_dir)
        
        logger.debug(f"Created output directory: {output_dir}")
        return output_dir
    
    def _create_metadata_file(self, directory: str):
        """Create a metadata file in the output directory."""
        metadata = {
            'novel_id': self.novel_id,
            'created_at': datetime.now().isoformat(),
            'config': self.config
        }
        
        metadata_path = os.path.join(directory, 'metadata.json')
        try:
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, indent=2)
        except Exception as e:
            logger.warning(f"Failed to create metadata file: {e}")
    
    def get_visualization_history(self) -> List[Dict[str, Any]]:
        """
        Get the history of generated visualizations.
        
        Returns:
            A list of visualization results as dictionaries
        """
        return [result.to_dict() for result in self.results_history]
    
    def save_visualization_history(self, path: Optional[str] = None) -> str:
        """
        Save the visualization history to a JSON file.
        
        Args:
            path: Optional path to save the history file
            
        Returns:
            The path to the saved history file
        """
        if path is None:
            path = os.path.join(self.output_dir, 'visualization_history.json')
        
        history = self.get_visualization_history()
        try:
            with open(path, 'w') as f:
                json.dump(history, f, indent=2)
            logger.info(f"Saved visualization history to {path}")
            return path
        except Exception as e:
            logger.error(f"Failed to save visualization history: {e}")
            raise VisualizationError(f"Failed to save visualization history: {e}")
    
    def _register_result(self, result: VisualizationResult):
        """Register a visualization result in the history."""
        self.results_history.append(result)
        
    def _get_options_instance(self, 
                             viz_type: str, 
                             options: Optional[Dict[str, Any]] = None) -> VisualizationOptions:
        """
        Get an options instance for the specified visualization type.
        
        Args:
            viz_type: The type of visualization
            options: Optional options dictionary
            
        Returns:
            An instance of the appropriate VisualizationOptions subclass
        """
        options_dict = options or {}
        
        # Map visualization types to options classes
        options_map = {
            'novel_structure': NovelStructureOptions,
            'character_relationships': CharacterRelationshipOptions,
            'timeline': TimelineOptions,
            'world_map': WorldMapOptions,
            'character_arcs': CharacterArcOptions,
            'theme_analysis': ThemeAnalysisOptions,
            'dashboard': DashboardOptions
        }
        
        # Get the options class for the visualization type
        options_class = options_map.get(viz_type, VisualizationOptions)
        
        # Create and return the options instance
        return options_class(**options_dict)
    
    def visualize_novel_structure(self, options: Optional[Dict[str, Any]] = None) -> VisualizationResult:
        """
        Generate a visualization of the novel's structure.
        
        Args:
            options: Optional configuration for the visualization
            
        Returns:
            A VisualizationResult object with the path to the generated visualization
        """
        try:
            logger.info("Generating novel structure visualization")
            
            # Get options
            options_obj = self._get_options_instance('novel_structure', options)
            
            # Create data provider
            from .data_providers import NovelStructureDataProvider
            data_provider = NovelStructureDataProvider(self.novel_id)
            
            # Create visualizer
            from .visualizers import NovelStructureVisualizer
            visualizer = NovelStructureVisualizer(data_provider)
            
            # Generate visualization
            result_path = os.path.join(self.output_dir, 'novel_structure.' + options_obj.output_format)
            result = visualizer.save(result_path, options_obj)
            
            # Register the result
            self._register_result(result)
            
            return result
        except Exception as e:
            logger.error(f"Error generating novel structure visualization: {e}")
            raise VisualizationError(f"Failed to generate novel structure visualization: {e}")
    
    def visualize_character_relationships(self, options: Optional[Dict[str, Any]] = None) -> VisualizationResult:
        """
        Generate a visualization of character relationships.
        
        Args:
            options: Optional configuration for the visualization
            
        Returns:
            A VisualizationResult object with the path to the generated visualization
        """
        try:
            logger.info("Generating character relationships visualization")
            
            # Get options
            options_obj = self._get_options_instance('character_relationships', options)
            
            # Create data provider
            from .data_providers import CharacterRelationshipDataProvider
            data_provider = CharacterRelationshipDataProvider(self.novel_id)
            
            # Create visualizer
            from .visualizers import CharacterRelationshipVisualizer
            visualizer = CharacterRelationshipVisualizer(data_provider)
            
            # Generate visualization
            result_path = os.path.join(self.output_dir, 'character_relationships.' + options_obj.output_format)
            result = visualizer.save(result_path, options_obj)
            
            # Register the result
            self._register_result(result)
            
            return result
        except Exception as e:
            logger.error(f"Error generating character relationships visualization: {e}")
            raise VisualizationError(f"Failed to generate character relationships visualization: {e}")
    
    def visualize_timeline(self, options: Optional[Dict[str, Any]] = None) -> VisualizationResult:
        """
        Generate a visualization of the novel's timeline.
        
        Args:
            options: Optional configuration for the visualization
            
        Returns:
            A VisualizationResult object with the path to the generated visualization
        """
        try:
            logger.info("Generating timeline visualization")
            
            # Get options
            options_obj = self._get_options_instance('timeline', options)
            
            # Create data provider
            from .data_providers import TimelineDataProvider
            data_provider = TimelineDataProvider(self.novel_id)
            
            # Create visualizer
            from .visualizers import TimelineVisualizer
            visualizer = TimelineVisualizer(data_provider)
            
            # Generate visualization
            result_path = os.path.join(self.output_dir, 'timeline.' + options_obj.output_format)
            result = visualizer.save(result_path, options_obj)
            
            # Register the result
            self._register_result(result)
            
            return result
        except Exception as e:
            logger.error(f"Error generating timeline visualization: {e}")
            raise VisualizationError(f"Failed to generate timeline visualization: {e}")
    
    def visualize_world_map(self, options: Optional[Dict[str, Any]] = None) -> VisualizationResult:
        """
        Generate a visualization of the novel's world map.
        
        Args:
            options: Optional configuration for the visualization
            
        Returns:
            A VisualizationResult object with the path to the generated visualization
        """
        try:
            logger.info("Generating world map visualization")
            
            # Get options
            options_obj = self._get_options_instance('world_map', options)
            
            # Create data provider
            from .data_providers import WorldMapDataProvider
            data_provider = WorldMapDataProvider(self.novel_id)
            
            # Create visualizer
            from .visualizers import WorldMapVisualizer
            visualizer = WorldMapVisualizer(data_provider)
            
            # Generate visualization
            result_path = os.path.join(self.output_dir, 'world_map.' + options_obj.output_format)
            result = visualizer.save(result_path, options_obj)
            
            # Register the result
            self._register_result(result)
            
            return result
        except Exception as e:
            logger.error(f"Error generating world map visualization: {e}")
            raise VisualizationError(f"Failed to generate world map visualization: {e}")
    
    def visualize_character_arcs(self, options: Optional[Dict[str, Any]] = None) -> VisualizationResult:
        """
        Generate a visualization of character arcs.
        
        Args:
            options: Optional configuration for the visualization
            
        Returns:
            A VisualizationResult object with the path to the generated visualization
        """
        try:
            logger.info("Generating character arcs visualization")
            
            # Get options
            options_obj = self._get_options_instance('character_arcs', options)
            
            # Create data provider
            from .data_providers import CharacterArcDataProvider
            data_provider = CharacterArcDataProvider(self.novel_id)
            
            # Create visualizer
            from .visualizers import CharacterArcVisualizer
            visualizer = CharacterArcVisualizer(data_provider)
            
            # Generate visualization
            result_path = os.path.join(self.output_dir, 'character_arcs.' + options_obj.output_format)
            result = visualizer.save(result_path, options_obj)
            
            # Register the result
            self._register_result(result)
            
            return result
        except Exception as e:
            logger.error(f"Error generating character arcs visualization: {e}")
            raise VisualizationError(f"Failed to generate character arcs visualization: {e}")
    
    def visualize_theme_analysis(self, options: Optional[Dict[str, Any]] = None) -> VisualizationResult:
        """
        Generate a visualization of theme analysis.
        
        Args:
            options: Optional configuration for the visualization
            
        Returns:
            A VisualizationResult object with the path to the generated visualization
        """
        try:
            logger.info("Generating theme analysis visualization")
            
            # Get options
            options_obj = self._get_options_instance('theme_analysis', options)
            
            # Create data provider
            from .data_providers import ThemeAnalysisDataProvider
            data_provider = ThemeAnalysisDataProvider(self.novel_id)
            
            # Create visualizer
            from .visualizers import ThemeAnalysisVisualizer
            visualizer = ThemeAnalysisVisualizer(data_provider)
            
            # Generate visualization
            result_path = os.path.join(self.output_dir, 'theme_analysis.' + options_obj.output_format)
            result = visualizer.save(result_path, options_obj)
            
            # Register the result
            self._register_result(result)
            
            return result
        except Exception as e:
            logger.error(f"Error generating theme analysis visualization: {e}")
            raise VisualizationError(f"Failed to generate theme analysis visualization: {e}")
    
    def generate_dashboard(self, options: Optional[Dict[str, Any]] = None) -> VisualizationResult:
        """
        Generate a comprehensive visualization dashboard.
        
        Args:
            options: Optional configuration for the dashboard
            
        Returns:
            A VisualizationResult object with the path to the generated dashboard
        """
        try:
            logger.info("Generating visualization dashboard")
            
            # Get options
            options_obj = self._get_options_instance('dashboard', options)
            
            # Create dashboard generator
            from .dashboard import DashboardGenerator
            generator = DashboardGenerator(self.novel_id, self.output_dir)
            
            # Generate dashboard
            result = generator.generate_dashboard(options_obj)
            
            # Register the result
            self._register_result(result)
            
            return result
        except Exception as e:
            logger.error(f"Error generating visualization dashboard: {e}")
            raise VisualizationError(f"Failed to generate visualization dashboard: {e}")
    
    def export_visualization(self, viz_type: str, format: str, path: Optional[str] = None, dpi: int = 300) -> str:
        """
        Export a visualization in the specified format.
        
        Args:
            viz_type: The type of visualization to export
            format: The format to export to (png, pdf, svg, etc.)
            path: Optional path to save the exported file
            dpi: DPI for the exported image (for raster formats)
            
        Returns:
            The path to the exported file
        """
        try:
            logger.info(f"Exporting {viz_type} visualization as {format}")
            
            # First, generate the visualization if it doesn't exist in history
            result = None
            for item in self.results_history:
                if item.visualization_type == viz_type:
                    result = item
                    break
            
            if result is None:
                # Generate the visualization
                if viz_type == 'novel_structure':
                    result = self.visualize_novel_structure()
                elif viz_type == 'character_relationships':
                    result = self.visualize_character_relationships()
                elif viz_type == 'timeline':
                    result = self.visualize_timeline()
                elif viz_type == 'world_map':
                    result = self.visualize_world_map()
                elif viz_type == 'character_arcs':
                    result = self.visualize_character_arcs()
                elif viz_type == 'theme_analysis':
                    result = self.visualize_theme_analysis()
                elif viz_type == 'dashboard':
                    result = self.generate_dashboard()
                else:
                    raise VisualizationError(f"Unknown visualization type: {viz_type}")
            
            # Create export service
            from .export import VisualizationExportService
            export_service = VisualizationExportService(self.output_dir)
            
            # Export the visualization
            if format.lower() == 'png':
                return export_service.export_to_png(result, dpi)
            elif format.lower() == 'pdf':
                return export_service.export_to_pdf(result)
            elif format.lower() == 'svg':
                return export_service.export_to_svg(result)
            else:
                raise VisualizationError(f"Unsupported export format: {format}")
        except Exception as e:
            logger.error(f"Error exporting visualization: {e}")
            raise VisualizationError(f"Failed to export visualization: {e}")
            
    def share_visualization(self, viz_type: str) -> str:
        """
        Generate a shareable link for a visualization.
        
        Args:
            viz_type: The type of visualization to share
            
        Returns:
            A shareable link to the visualization
        """
        try:
            logger.info(f"Sharing {viz_type} visualization")
            
            # First, generate the visualization if it doesn't exist in history
            result = None
            for item in self.results_history:
                if item.visualization_type == viz_type:
                    result = item
                    break
            
            if result is None:
                # Generate the visualization
                if viz_type == 'novel_structure':
                    result = self.visualize_novel_structure()
                elif viz_type == 'character_relationships':
                    result = self.visualize_character_relationships()
                elif viz_type == 'timeline':
                    result = self.visualize_timeline()
                elif viz_type == 'world_map':
                    result = self.visualize_world_map()
                elif viz_type == 'character_arcs':
                    result = self.visualize_character_arcs()
                elif viz_type == 'theme_analysis':
                    result = self.visualize_theme_analysis()
                elif viz_type == 'dashboard':
                    result = self.generate_dashboard()
                else:
                    raise VisualizationError(f"Unknown visualization type: {viz_type}")
            
            # Create sharing service
            sharing_service = VisualizationSharingService(
                os.path.join(self.output_dir, 'shared'),
                self.config.get('share_base_url')
            )
            
            # Generate share link
            share_link = sharing_service.generate_share_link(result)
            
            return share_link
        except Exception as e:
            logger.error(f"Error sharing visualization: {e}")
            raise VisualizationError(f"Failed to share visualization: {e}")
    
    def create_export_package(self, viz_types: List[str], formats: List[str]) -> str:
        """
        Create an export package with multiple visualizations.
        
        Args:
            viz_types: List of visualization types to include
            formats: List of formats to export to (png, pdf, svg)
            
        Returns:
            Path to the export package
        """
        try:
            logger.info(f"Creating export package for {viz_types}")
            
            # Generate all requested visualizations
            results = []
            for viz_type in viz_types:
                # Check if the visualization already exists in history
                result = None
                for item in self.results_history:
                    if item.visualization_type == viz_type:
                        result = item
                        break
                
                if result is None:
                    # Generate the visualization
                    if viz_type == 'novel_structure':
                        result = self.visualize_novel_structure()
                    elif viz_type == 'character_relationships':
                        result = self.visualize_character_relationships()
                    elif viz_type == 'timeline':
                        result = self.visualize_timeline()
                    elif viz_type == 'world_map':
                        result = self.visualize_world_map()
                    elif viz_type == 'character_arcs':
                        result = self.visualize_character_arcs()
                    elif viz_type == 'theme_analysis':
                        result = self.visualize_theme_analysis()
                    elif viz_type == 'dashboard':
                        result = self.generate_dashboard()
                    else:
                        logger.warning(f"Unknown visualization type: {viz_type}")
                        continue
                
                results.append(result)
            
            # Create sharing service
            sharing_service = VisualizationSharingService(
                os.path.join(self.output_dir, 'shared'),
                self.config.get('share_base_url')
            )
            
            # Create export package
            package_path = sharing_service.create_export_package(results, formats)
            
            return package_path
        except Exception as e:
            logger.error(f"Error creating export package: {e}")
            raise VisualizationError(f"Failed to create export package: {e}")
    
    def generate(self, viz_type: str, options: Optional[Dict[str, Any]] = None) -> VisualizationResult:
        """
        Generate a visualization of the specified type.
        
        Args:
            viz_type: The type of visualization to generate
            options: Optional configuration for the visualization
            
        Returns:
            A VisualizationResult object with the path to the generated visualization
        """
        try:
            logger.info(f"Generating {viz_type} visualization")
            
            # Map visualization types to their respective methods
            viz_methods = {
                'novel_structure': self.visualize_novel_structure,
                'character_relationships': self.visualize_character_relationships,
                'timeline': self.visualize_timeline,
                'world_map': self.visualize_world_map,
                'character_arcs': self.visualize_character_arcs,
                'theme_analysis': self.visualize_theme_analysis,
                'dashboard': self.generate_dashboard
            }
            
            # Get the appropriate method for the visualization type
            viz_method = viz_methods.get(viz_type)
            if not viz_method:
                raise VisualizationError(f"Unknown visualization type: {viz_type}")
            
            # Generate the visualization
            result = viz_method(options)
            
            return result
        except Exception as e:
            logger.error(f"Error generating {viz_type} visualization: {e}")
            raise VisualizationError(f"Failed to generate {viz_type} visualization: {e}")
    
    def share_dashboard(self, include_components: bool = True) -> str:
        """
        Share a dashboard with all visualizations.
        
        Args:
            include_components: Whether to include component visualizations
            
        Returns:
            A shareable link to the dashboard
        """
        try:
            logger.info("Sharing dashboard")
            
            # First, generate the dashboard if it doesn't exist in history
            dashboard_result = None
            for item in self.results_history:
                if item.visualization_type == 'dashboard':
                    dashboard_result = item
                    break
            
            if dashboard_result is None:
                # Generate the dashboard
                dashboard_result = self.generate_dashboard()
            
            # Create sharing service
            sharing_service = VisualizationSharingService(
                os.path.join(self.output_dir, 'shared'),
                self.config.get('share_base_url')
            )
            
            # Export the dashboard
            export_path = sharing_service.export_dashboard(dashboard_result, include_components)
            
            # Generate share link for the exported dashboard
            from .results import DashboardVisualizationResult
            export_result = DashboardVisualizationResult(
                file_path=export_path,
                visualization_type='dashboard',
                metadata={
                    'novel_id': self.novel_id,
                    'exported': True,
                    'include_components': include_components
                },
                title=f"Exported Dashboard - Novel {self.novel_id}",
                description=f"Exported dashboard for novel {self.novel_id}"
            )
            
            share_link = sharing_service.generate_share_link(export_result)
            
            return share_link
        except Exception as e:
            logger.error(f"Error sharing dashboard: {e}")
            raise VisualizationError(f"Failed to share dashboard: {e}")