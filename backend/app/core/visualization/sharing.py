"""
Sharing functionality for visualizations.
"""

import os
import logging
import json
import shutil
import uuid
import zipfile
from typing import Dict, Any, Optional, List, Union
from datetime import datetime
from pathlib import Path

from .base import VisualizationError
from .results import VisualizationResult, ImageVisualizationResult, HtmlVisualizationResult, DashboardVisualizationResult
from .export import VisualizationExportService

logger = logging.getLogger(__name__)

class VisualizationSharingService:
    """Service for sharing visualizations."""
    
    def __init__(self, output_dir: Optional[str] = None, share_base_url: Optional[str] = None):
        """
        Initialize the sharing service.
        
        Args:
            output_dir: Directory to save shared visualizations (optional)
            share_base_url: Base URL for shared visualizations (optional)
        """
        # Set output directory
        if output_dir:
            self.output_dir = output_dir
        else:
            self.output_dir = os.path.join(os.getcwd(), 'shared')
        
        # Set share base URL
        if share_base_url:
            self.share_base_url = share_base_url
        else:
            self.share_base_url = 'http://localhost:8000/api/v1/visualizations/shared'
        
        # Create output directory if it doesn't exist
        os.makedirs(self.output_dir, exist_ok=True)
    
    def generate_share_link(self, result: VisualizationResult) -> str:
        """
        Generate a shareable link for a visualization.
        
        Args:
            result: The visualization result to share
            
        Returns:
            A shareable link to the visualization
        """
        # Create a unique ID for the shared visualization
        share_id = str(uuid.uuid4())
        
        # Create a directory for the shared visualization
        share_dir = os.path.join(self.output_dir, share_id)
        os.makedirs(share_dir, exist_ok=True)
        
        # Copy the visualization file to the share directory
        share_path = os.path.join(share_dir, os.path.basename(result.file_path))
        shutil.copy2(result.file_path, share_path)
        
        # Create a metadata file
        metadata = {
            'id': share_id,
            'visualization_type': result.visualization_type,
            'format': result.format,
            'title': result.title,
            'description': result.description,
            'created_at': datetime.now().isoformat(),
            'original_path': result.file_path,
            'shared_path': share_path
        }
        
        metadata_path = os.path.join(share_dir, 'metadata.json')
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2)
        
        # Generate the share link
        share_link = f"{self.share_base_url}/{share_id}"
        
        return share_link
    
    def create_export_package(self, results: List[VisualizationResult], formats: List[str]) -> str:
        """
        Create a shareable export package with multiple visualizations.
        
        Args:
            results: List of visualization results to include
            formats: List of formats to export to (png, pdf, svg)
            
        Returns:
            Path to the export package
        """
        # Create a unique ID for the export package
        package_id = str(uuid.uuid4())
        
        # Create a directory for the export package
        package_dir = os.path.join(self.output_dir, package_id)
        os.makedirs(package_dir, exist_ok=True)
        
        # Create an export service
        export_service = VisualizationExportService(package_dir)
        
        # Export all visualizations
        exports = {}
        for fmt in formats:
            exports[fmt] = []
            
            for result in results:
                try:
                    if fmt == 'png':
                        path = export_service.export_to_png(result)
                    elif fmt == 'pdf':
                        path = export_service.export_to_pdf(result)
                    elif fmt == 'svg':
                        path = export_service.export_to_svg(result)
                    else:
                        logger.warning(f"Unsupported export format: {fmt}")
                        continue
                    
                    exports[fmt].append(path)
                except Exception as e:
                    logger.error(f"Failed to export {result.visualization_type} to {fmt}: {e}")
        
        # Create a zip file
        zip_path = os.path.join(self.output_dir, f'export_package_{package_id}.zip')
        
        with zipfile.ZipFile(zip_path, 'w') as zipf:
            # Add all exported files to the zip
            for fmt, paths in exports.items():
                for path in paths:
                    zipf.write(path, os.path.join(fmt, os.path.basename(path)))
            
            # Create and add a metadata file
            metadata = {
                'id': package_id,
                'created_at': datetime.now().isoformat(),
                'formats': formats,
                'visualization_count': len(results),
                'visualization_types': [result.visualization_type for result in results]
            }
            
            metadata_path = os.path.join(package_dir, 'metadata.json')
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2)
            
            zipf.write(metadata_path, 'metadata.json')
        
        return zip_path
    
    def export_dashboard(self, dashboard_result: DashboardVisualizationResult, include_components: bool = True) -> str:
        """
        Export a dashboard for sharing.
        
        Args:
            dashboard_result: The dashboard visualization result to export
            include_components: Whether to include component visualizations
            
        Returns:
            Path to the exported dashboard package
        """
        # Create a unique ID for the dashboard export
        export_id = str(uuid.uuid4())
        
        # Create a directory for the dashboard export
        export_dir = os.path.join(self.output_dir, export_id)
        os.makedirs(export_dir, exist_ok=True)
        
        # Copy the dashboard HTML file
        dashboard_path = os.path.join(export_dir, os.path.basename(dashboard_result.file_path))
        shutil.copy2(dashboard_result.file_path, dashboard_path)
        
        # If including components, copy all component files
        if include_components and dashboard_result.component_results:
            components_dir = os.path.join(export_dir, 'components')
            os.makedirs(components_dir, exist_ok=True)
            
            for component in dashboard_result.component_results:
                if component.exists():
                    component_path = os.path.join(components_dir, os.path.basename(component.file_path))
                    shutil.copy2(component.file_path, component_path)
        
        # Create a metadata file
        metadata = {
            'id': export_id,
            'visualization_type': 'dashboard',
            'format': 'html',
            'title': dashboard_result.title,
            'description': dashboard_result.description,
            'created_at': datetime.now().isoformat(),
            'original_path': dashboard_result.file_path,
            'exported_path': dashboard_path,
            'include_components': include_components,
            'component_count': len(dashboard_result.component_results) if dashboard_result.component_results else 0
        }
        
        metadata_path = os.path.join(export_dir, 'metadata.json')
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2)
        
        # Create a zip file
        zip_path = os.path.join(self.output_dir, f'dashboard_export_{export_id}.zip')
        
        with zipfile.ZipFile(zip_path, 'w') as zipf:
            # Add the dashboard HTML file
            zipf.write(dashboard_path, os.path.basename(dashboard_path))
            
            # Add the metadata file
            zipf.write(metadata_path, 'metadata.json')
            
            # Add component files if included
            if include_components and dashboard_result.component_results:
                for component in dashboard_result.component_results:
                    if component.exists():
                        component_path = os.path.join(components_dir, os.path.basename(component.file_path))
                        zipf.write(component_path, os.path.join('components', os.path.basename(component_path)))
        
        return zip_path