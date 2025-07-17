"""
Utility functions for processing visualization results.
"""

import os
import json
import logging
import shutil
from typing import Dict, Any, Optional, List, Union
from datetime import datetime

from .results import VisualizationResult, ImageVisualizationResult, HtmlVisualizationResult, DashboardVisualizationResult

logger = logging.getLogger(__name__)

def save_result_metadata(result: VisualizationResult, metadata_path: Optional[str] = None) -> str:
    """
    Save visualization result metadata to a JSON file.
    
    Args:
        result: The visualization result to save metadata for
        metadata_path: Optional path to save the metadata file
        
    Returns:
        Path to the saved metadata file
    """
    if metadata_path is None:
        base_name, _ = os.path.splitext(result.file_path)
        metadata_path = f"{base_name}_metadata.json"
    
    try:
        # Convert result to dictionary
        result_dict = result.to_dict()
        
        # Write metadata to file
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(result_dict, f, indent=2)
        
        return metadata_path
    except Exception as e:
        logger.error(f"Failed to save result metadata: {e}")
        return ""

def load_result_from_metadata(metadata_path: str) -> Optional[VisualizationResult]:
    """
    Load a visualization result from a metadata file.
    
    Args:
        metadata_path: Path to the metadata file
        
    Returns:
        The loaded visualization result, or None if loading failed
    """
    try:
        # Read metadata from file
        with open(metadata_path, 'r', encoding='utf-8') as f:
            result_dict = json.load(f)
        
        # Determine the appropriate result class based on format
        format = result_dict.get('format', '')
        visualization_type = result_dict.get('visualization_type', '')
        
        if visualization_type == 'dashboard':
            return DashboardVisualizationResult.from_dict(result_dict)
        elif format == 'html':
            return HtmlVisualizationResult.from_dict(result_dict)
        elif format in ['png', 'jpg', 'jpeg', 'svg']:
            return ImageVisualizationResult.from_dict(result_dict)
        else:
            return VisualizationResult.from_dict(result_dict)
    except Exception as e:
        logger.error(f"Failed to load result from metadata: {e}")
        return None

def copy_result_with_dependencies(result: VisualizationResult, destination_dir: str) -> Optional[VisualizationResult]:
    """
    Copy a visualization result and its dependencies to a new location.
    
    Args:
        result: The visualization result to copy
        destination_dir: Destination directory
        
    Returns:
        A new visualization result pointing to the copied files, or None if copying failed
    """
    try:
        # Create destination directory if it doesn't exist
        os.makedirs(destination_dir, exist_ok=True)
        
        # Copy the main file
        file_name = os.path.basename(result.file_path)
        destination_path = os.path.join(destination_dir, file_name)
        shutil.copy2(result.file_path, destination_path)
        
        # Create a new result with the copied file
        if isinstance(result, DashboardVisualizationResult):
            new_result = DashboardVisualizationResult(
                file_path=destination_path,
                metadata=result.metadata,
                title=result.title,
                description=result.description,
                dependencies=[],  # Will be updated below
                is_interactive=result.is_interactive
            )
            
            # Copy component results
            for component in result.component_results:
                component_dir = os.path.join(destination_dir, component.visualization_type)
                component_copy = copy_result_with_dependencies(component, component_dir)
                if component_copy:
                    new_result.add_component(component_copy)
            
            # Update HTML with new component paths
            new_result.update_html_with_components()
            
        elif isinstance(result, HtmlVisualizationResult):
            # Copy dependencies
            new_dependencies = []
            for dep in result.dependencies:
                dep_path = os.path.join(os.path.dirname(result.file_path), dep)
                if os.path.exists(dep_path):
                    dep_name = os.path.basename(dep_path)
                    dep_dest = os.path.join(destination_dir, dep_name)
                    shutil.copy2(dep_path, dep_dest)
                    new_dependencies.append(dep_name)
            
            new_result = HtmlVisualizationResult(
                file_path=destination_path,
                visualization_type=result.visualization_type,
                metadata=result.metadata,
                title=result.title,
                description=result.description,
                dependencies=new_dependencies,
                is_interactive=result.is_interactive
            )
        elif isinstance(result, ImageVisualizationResult):
            new_result = ImageVisualizationResult(
                file_path=destination_path,
                format=result.format,
                visualization_type=result.visualization_type,
                metadata=result.metadata,
                title=result.title,
                description=result.description,
                width=result.width,
                height=result.height,
                dpi=result.dpi
            )
        else:
            new_result = VisualizationResult(
                file_path=destination_path,
                format=result.format,
                visualization_type=result.visualization_type,
                metadata=result.metadata,
                title=result.title,
                description=result.description
            )
        
        # Save metadata for the new result
        save_result_metadata(new_result, f"{os.path.splitext(destination_path)[0]}_metadata.json")
        
        return new_result
    except Exception as e:
        logger.error(f"Failed to copy result with dependencies: {e}")
        return None

def batch_process_results(results: List[VisualizationResult], 
                          process_func: callable, 
                          **kwargs) -> Dict[str, Any]:
    """
    Process multiple visualization results with the same function.
    
    Args:
        results: List of visualization results to process
        process_func: Function to apply to each result
        **kwargs: Additional arguments to pass to the process function
        
    Returns:
        Dictionary mapping result IDs to process results
    """
    processed_results = {}
    
    for result in results:
        try:
            # Generate a result ID based on visualization type and file name
            result_id = f"{result.visualization_type}_{os.path.basename(result.file_path)}"
            
            # Process the result
            processed = process_func(result, **kwargs)
            
            # Store the processed result
            processed_results[result_id] = processed
        except Exception as e:
            logger.error(f"Failed to process result {result.file_path}: {e}")
            processed_results[f"{result.visualization_type}_{os.path.basename(result.file_path)}"] = None
    
    return processed_results

def find_results_in_directory(directory: str, 
                              visualization_type: Optional[str] = None, 
                              format: Optional[str] = None) -> List[VisualizationResult]:
    """
    Find visualization results in a directory by looking for metadata files.
    
    Args:
        directory: Directory to search in
        visualization_type: Optional filter by visualization type
        format: Optional filter by format
        
    Returns:
        List of found visualization results
    """
    results = []
    
    try:
        # Walk through the directory
        for root, _, files in os.walk(directory):
            # Look for metadata files
            for file in files:
                if file.endswith('_metadata.json'):
                    metadata_path = os.path.join(root, file)
                    
                    # Load the result from metadata
                    result = load_result_from_metadata(metadata_path)
                    
                    # Apply filters
                    if result and (visualization_type is None or result.visualization_type == visualization_type) and \
                       (format is None or result.format == format):
                        results.append(result)
    except Exception as e:
        logger.error(f"Failed to find results in directory: {e}")
    
    return results