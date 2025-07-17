"""
Unit tests for the visualization result models and utilities.
"""

import os
import sys
import unittest
import tempfile
import json
import shutil
from unittest.mock import MagicMock, patch, mock_open

# Add the parent directory to the path so we can import the app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.app.core.visualization.base import VisualizationResult
from backend.app.core.visualization.results import (
    ImageVisualizationResult,
    HtmlVisualizationResult,
    DashboardVisualizationResult
)
from backend.app.core.visualization.results_utils import (
    save_result_metadata,
    load_result_from_metadata,
    copy_result_with_dependencies,
    batch_process_results,
    find_results_in_directory
)


class TestVisualizationResultModels(unittest.TestCase):
    """Test the visualization result model classes."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create temporary directory for test files
        self.temp_dir = tempfile.mkdtemp()
        
        # Create sample visualization results
        self.image_result = ImageVisualizationResult(
            file_path=os.path.join(self.temp_dir, 'test_image.png'),
            format='png',
            visualization_type='novel_structure',
            metadata={'novel_id': 123},
            title='Test Image',
            description='Test image description',
            width=800,
            height=600,
            dpi=100
        )
        
        self.html_result = HtmlVisualizationResult(
            file_path=os.path.join(self.temp_dir, 'test_html.html'),
            visualization_type='dashboard',
            metadata={'novel_id': 123},
            title='Test HTML',
            description='Test HTML description',
            dependencies=['style.css', 'script.js'],
            is_interactive=True
        )
        
        self.dashboard_result = DashboardVisualizationResult(
            file_path=os.path.join(self.temp_dir, 'test_dashboard.html'),
            metadata={'novel_id': 123},
            title='Test Dashboard',
            description='Test dashboard description',
            dependencies=['dashboard.css', 'dashboard.js'],
            is_interactive=True,
            component_results=[self.image_result]
        )
        
        # Create the test files
        with open(self.image_result.file_path, 'w') as f:
            f.write('Mock image content')
        
        with open(self.html_result.file_path, 'w') as f:
            f.write('<html><body>Mock HTML content</body></html>')
        
        with open(self.dashboard_result.file_path, 'w') as f:
            f.write('<html><body>Mock dashboard content</body></html>')
        
        # Create dependency files
        for dep in self.html_result.dependencies:
            with open(os.path.join(self.temp_dir, dep), 'w') as f:
                f.write(f'Mock content for {dep}')
        
        for dep in self.dashboard_result.dependencies:
            with open(os.path.join(self.temp_dir, dep), 'w') as f:
                f.write(f'Mock content for {dep}')
    
    def tearDown(self):
        """Clean up after tests."""
        shutil.rmtree(self.temp_dir)
    
    def test_visualization_result_to_dict(self):
        """Test converting visualization result to dictionary."""
        result_dict = self.image_result.to_dict()
        
        self.assertEqual(result_dict['file_path'], self.image_result.file_path)
        self.assertEqual(result_dict['format'], 'png')
        self.assertEqual(result_dict['visualization_type'], 'novel_structure')
        self.assertEqual(result_dict['title'], 'Test Image')
        self.assertEqual(result_dict['width'], 800)
        self.assertEqual(result_dict['height'], 600)
        self.assertEqual(result_dict['dpi'], 100)
    
    def test_visualization_result_from_dict(self):
        """Test creating visualization result from dictionary."""
        result_dict = self.image_result.to_dict()
        new_result = ImageVisualizationResult.from_dict(result_dict)
        
        self.assertEqual(new_result.file_path, self.image_result.file_path)
        self.assertEqual(new_result.format, 'png')
        self.assertEqual(new_result.visualization_type, 'novel_structure')
        self.assertEqual(new_result.title, 'Test Image')
        self.assertEqual(new_result.width, 800)
        self.assertEqual(new_result.height, 600)
        self.assertEqual(new_result.dpi, 100)
    
    def test_html_visualization_result_to_dict(self):
        """Test converting HTML visualization result to dictionary."""
        result_dict = self.html_result.to_dict()
        
        self.assertEqual(result_dict['file_path'], self.html_result.file_path)
        self.assertEqual(result_dict['format'], 'html')
        self.assertEqual(result_dict['visualization_type'], 'dashboard')
        self.assertEqual(result_dict['title'], 'Test HTML')
        self.assertEqual(result_dict['dependencies'], ['style.css', 'script.js'])
        self.assertEqual(result_dict['is_interactive'], True)
    
    def test_dashboard_visualization_result_to_dict(self):
        """Test converting dashboard visualization result to dictionary."""
        result_dict = self.dashboard_result.to_dict()
        
        self.assertEqual(result_dict['file_path'], self.dashboard_result.file_path)
        self.assertEqual(result_dict['format'], 'html')
        self.assertEqual(result_dict['visualization_type'], 'dashboard')
        self.assertEqual(result_dict['title'], 'Test Dashboard')
        self.assertEqual(result_dict['dependencies'], ['dashboard.css', 'dashboard.js'])
        self.assertEqual(result_dict['is_interactive'], True)
        self.assertEqual(len(result_dict['component_results']), 1)
        self.assertEqual(result_dict['component_results'][0]['visualization_type'], 'novel_structure')
    
    def test_dashboard_add_component(self):
        """Test adding a component to a dashboard."""
        new_component = ImageVisualizationResult(
            file_path=os.path.join(self.temp_dir, 'new_component.png'),
            format='png',
            visualization_type='character_relationships',
            metadata={'novel_id': 123},
            title='New Component',
            description='New component description',
            width=800,
            height=600,
            dpi=100
        )
        
        # Create the test file
        with open(new_component.file_path, 'w') as f:
            f.write('Mock new component content')
        
        # Add the component
        self.dashboard_result.add_component(new_component)
        
        # Verify the component was added
        self.assertEqual(len(self.dashboard_result.component_results), 2)
        self.assertEqual(self.dashboard_result.component_results[1].visualization_type, 'character_relationships')
        
        # Test get_component_by_type
        component = self.dashboard_result.get_component_by_type('character_relationships')
        self.assertIsNotNone(component)
        self.assertEqual(component.title, 'New Component')
        
        # Test get_components_by_type
        components = self.dashboard_result.get_components_by_type('novel_structure')
        self.assertEqual(len(components), 1)
        self.assertEqual(components[0].title, 'Test Image')


class TestVisualizationResultUtils(unittest.TestCase):
    """Test the visualization result utility functions."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create temporary directory for test files
        self.temp_dir = tempfile.mkdtemp()
        
        # Create sample visualization results
        self.image_result = ImageVisualizationResult(
            file_path=os.path.join(self.temp_dir, 'test_image.png'),
            format='png',
            visualization_type='novel_structure',
            metadata={'novel_id': 123},
            title='Test Image',
            description='Test image description',
            width=800,
            height=600,
            dpi=100
        )
        
        self.html_result = HtmlVisualizationResult(
            file_path=os.path.join(self.temp_dir, 'test_html.html'),
            visualization_type='dashboard',
            metadata={'novel_id': 123},
            title='Test HTML',
            description='Test HTML description',
            dependencies=['style.css', 'script.js'],
            is_interactive=True
        )
        
        # Create the test files
        with open(self.image_result.file_path, 'w') as f:
            f.write('Mock image content')
        
        with open(self.html_result.file_path, 'w') as f:
            f.write('<html><body>Mock HTML content</body></html>')
        
        # Create dependency files
        for dep in self.html_result.dependencies:
            with open(os.path.join(self.temp_dir, dep), 'w') as f:
                f.write(f'Mock content for {dep}')
    
    def tearDown(self):
        """Clean up after tests."""
        shutil.rmtree(self.temp_dir)
    
    def test_save_result_metadata(self):
        """Test saving result metadata."""
        metadata_path = save_result_metadata(self.image_result)
        
        # Verify the metadata file was created
        self.assertTrue(os.path.exists(metadata_path))
        
        # Verify the metadata content
        with open(metadata_path, 'r') as f:
            metadata = json.load(f)
        
        self.assertEqual(metadata['file_path'], self.image_result.file_path)
        self.assertEqual(metadata['format'], 'png')
        self.assertEqual(metadata['visualization_type'], 'novel_structure')
        self.assertEqual(metadata['title'], 'Test Image')
    
    def test_load_result_from_metadata(self):
        """Test loading result from metadata."""
        # Save metadata
        metadata_path = save_result_metadata(self.image_result)
        
        # Load result from metadata
        result = load_result_from_metadata(metadata_path)
        
        # Verify the result
        self.assertIsInstance(result, ImageVisualizationResult)
        self.assertEqual(result.file_path, self.image_result.file_path)
        self.assertEqual(result.format, 'png')
        self.assertEqual(result.visualization_type, 'novel_structure')
        self.assertEqual(result.title, 'Test Image')
    
    def test_copy_result_with_dependencies(self):
        """Test copying result with dependencies."""
        # Create destination directory
        dest_dir = os.path.join(self.temp_dir, 'dest')
        os.makedirs(dest_dir, exist_ok=True)
        
        # Copy result with dependencies
        new_result = copy_result_with_dependencies(self.html_result, dest_dir)
        
        # Verify the result
        self.assertIsInstance(new_result, HtmlVisualizationResult)
        self.assertTrue(os.path.exists(new_result.file_path))
        self.assertEqual(os.path.dirname(new_result.file_path), dest_dir)
        
        # Verify dependencies were copied
        for dep in self.html_result.dependencies:
            self.assertTrue(os.path.exists(os.path.join(dest_dir, dep)))
    
    def test_batch_process_results(self):
        """Test batch processing results."""
        # Define a simple process function
        def process_func(result, prefix='processed_'):
            return f"{prefix}{result.title}"
        
        # Batch process results
        results = batch_process_results(
            [self.image_result, self.html_result],
            process_func,
            prefix='test_'
        )
        
        # Verify the results
        self.assertEqual(len(results), 2)
        self.assertEqual(results[f"novel_structure_{os.path.basename(self.image_result.file_path)}"], 'test_Test Image')
        self.assertEqual(results[f"dashboard_{os.path.basename(self.html_result.file_path)}"], 'test_Test HTML')
    
    def test_find_results_in_directory(self):
        """Test finding results in directory."""
        # Save metadata for both results
        save_result_metadata(self.image_result)
        save_result_metadata(self.html_result)
        
        # Find all results
        results = find_results_in_directory(self.temp_dir)
        
        # Verify the results
        self.assertEqual(len(results), 2)
        
        # Find results by type
        image_results = find_results_in_directory(self.temp_dir, visualization_type='novel_structure')
        self.assertEqual(len(image_results), 1)
        self.assertEqual(image_results[0].visualization_type, 'novel_structure')
        
        # Find results by format
        html_results = find_results_in_directory(self.temp_dir, format='html')
        self.assertEqual(len(html_results), 1)
        self.assertEqual(html_results[0].format, 'html')


if __name__ == '__main__':
    unittest.main()