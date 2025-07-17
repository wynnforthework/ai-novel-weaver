"""
Unit tests for the visualization dashboard.
"""

import os
import sys
import unittest
from unittest.mock import MagicMock, patch

# Add the parent directory to the path so we can import the app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.app.core.visualization.dashboard import DashboardGenerator
from backend.app.core.visualization.options import DashboardOptions
from backend.app.core.visualization.results import (
    DashboardVisualizationResult,
    ImageVisualizationResult,
    HtmlVisualizationResult
)
from backend.app.core.visualization.base import VisualizationError


class TestDashboardGenerator(unittest.TestCase):
    """Test the DashboardGenerator class."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Mock the NovelVisualizer
        self.patcher = patch('backend.app.core.visualization.dashboard.NovelVisualizer')
        self.mock_visualizer_class = self.patcher.start()
        self.mock_visualizer = MagicMock()
        self.mock_visualizer_class.return_value = self.mock_visualizer
        
        # Create sample visualization results
        self.sample_results = {
            'novel_structure': ImageVisualizationResult(
                file_path='/path/to/novel_structure.png',
                format='png',
                visualization_type='novel_structure',
                metadata={'novel_id': 123},
                title='Novel Structure',
                description='Visualization of novel structure',
                width=800,
                height=600,
                dpi=100
            ),
            'character_relationships': ImageVisualizationResult(
                file_path='/path/to/character_relationships.png',
                format='png',
                visualization_type='character_relationships',
                metadata={'novel_id': 123},
                title='Character Relationships',
                description='Visualization of character relationships',
                width=800,
                height=600,
                dpi=100
            ),
            'timeline': ImageVisualizationResult(
                file_path='/path/to/timeline.png',
                format='png',
                visualization_type='timeline',
                metadata={'novel_id': 123},
                title='Timeline',
                description='Visualization of story timeline',
                width=800,
                height=600,
                dpi=100
            ),
            'world_map': ImageVisualizationResult(
                file_path='/path/to/world_map.png',
                format='png',
                visualization_type='world_map',
                metadata={'novel_id': 123},
                title='World Map',
                description='Visualization of world map',
                width=800,
                height=600,
                dpi=100
            ),
            'character_arcs': ImageVisualizationResult(
                file_path='/path/to/character_arcs.png',
                format='png',
                visualization_type='character_arcs',
                metadata={'novel_id': 123},
                title='Character Arcs',
                description='Visualization of character arcs',
                width=800,
                height=600,
                dpi=100
            ),
            'theme_analysis': ImageVisualizationResult(
                file_path='/path/to/theme_analysis.png',
                format='png',
                visualization_type='theme_analysis',
                metadata={'novel_id': 123},
                title='Theme Analysis',
                description='Visualization of theme analysis',
                width=800,
                height=600,
                dpi=100
            )
        }
        
        # Configure mock visualizer methods
        self.mock_visualizer.visualize_novel_structure.return_value = self.sample_results['novel_structure']
        self.mock_visualizer.visualize_character_relationships.return_value = self.sample_results['character_relationships']
        self.mock_visualizer.visualize_timeline.return_value = self.sample_results['timeline']
        self.mock_visualizer.visualize_world_map.return_value = self.sample_results['world_map']
        self.mock_visualizer.visualize_character_arcs.return_value = self.sample_results['character_arcs']
        self.mock_visualizer.visualize_theme_analysis.return_value = self.sample_results['theme_analysis']
        
        # Create the dashboard generator
        self.dashboard_generator = DashboardGenerator(123)
    
    def tearDown(self):
        """Tear down test fixtures."""
        self.patcher.stop()
    
    @patch('os.makedirs')
    @patch('os.path.exists')
    @patch('builtins.open')
    def test_initialization(self, mock_open, mock_exists, mock_makedirs):
        """Test initialization."""
        generator = DashboardGenerator(123)
        self.assertEqual(generator.novel_id, 123)
        self.assertIsNotNone(generator.visualizer)
        self.assertIsNotNone(generator.template_dir)
        mock_makedirs.assert_called_once()
    
    @patch('os.makedirs')
    @patch('os.path.exists')
    @patch('builtins.open')
    def test_generate_dashboard(self, mock_open, mock_exists, mock_makedirs):
        """Test dashboard generation."""
        # Configure mocks
        mock_exists.return_value = False
        
        # Create options
        options = DashboardOptions(
            layout='grid',
            visualizations=['novel_structure', 'character_relationships', 'timeline'],
            interactive=True
        )
        
        # Generate dashboard
        result = self.dashboard_generator.generate_dashboard(options)
        
        # Verify result
        self.assertIsInstance(result, DashboardVisualizationResult)
        self.assertEqual(result.visualization_type, 'dashboard')
        self.assertEqual(result.format, 'html')
        self.assertEqual(len(result.component_results), 3)
        
        # Verify mocks were called correctly
        self.mock_visualizer.visualize_novel_structure.assert_called_once()
        self.mock_visualizer.visualize_character_relationships.assert_called_once()
        self.mock_visualizer.visualize_timeline.assert_called_once()
        self.mock_visualizer.visualize_world_map.assert_not_called()
        self.mock_visualizer.visualize_character_arcs.assert_not_called()
        self.mock_visualizer.visualize_theme_analysis.assert_not_called()
    
    @patch('os.makedirs')
    @patch('os.path.exists')
    @patch('builtins.open')
    def test_generate_dashboard_lazy(self, mock_open, mock_exists, mock_makedirs):
        """Test lazy dashboard generation."""
        # Configure mocks
        mock_exists.return_value = False
        
        # Create options
        options = DashboardOptions(
            layout='tabs',
            visualizations=['novel_structure', 'character_relationships', 'timeline'],
            interactive=True
        )
        
        # Generate dashboard
        result = self.dashboard_generator.generate_dashboard_lazy(options)
        
        # Verify result
        self.assertIsInstance(result, DashboardVisualizationResult)
        self.assertEqual(result.visualization_type, 'dashboard')
        self.assertEqual(result.format, 'html')
        self.assertEqual(len(result.component_results), 0)  # No components in lazy loading
        self.assertTrue(result.metadata.get('lazy_loading', False))
        
        # Verify visualizer methods were not called
        self.mock_visualizer.visualize_novel_structure.assert_not_called()
        self.mock_visualizer.visualize_character_relationships.assert_not_called()
        self.mock_visualizer.visualize_timeline.assert_not_called()
    
    @patch('os.makedirs')
    @patch('os.path.exists')
    @patch('builtins.open')
    def test_get_cached_visualizations(self, mock_open, mock_exists, mock_makedirs):
        """Test getting cached visualizations."""
        # Configure mock visualizer
        self.mock_visualizer.get_visualization_history.return_value = [
            {
                'visualization_type': 'novel_structure',
                'file_path': '/path/to/novel_structure.png',
                'creation_time': '2023-01-01T12:00:00'
            },
            {
                'visualization_type': 'character_relationships',
                'file_path': '/path/to/character_relationships.png',
                'creation_time': '2023-01-01T12:05:00'
            },
            {
                'visualization_type': 'novel_structure',
                'file_path': '/path/to/novel_structure_old.png',
                'creation_time': '2023-01-01T11:00:00'
            }
        ]
        
        # Get cached visualizations
        cached = self.dashboard_generator.get_cached_visualizations()
        
        # Verify result
        self.assertIn('novel_structure', cached)
        self.assertIn('character_relationships', cached)
        self.assertEqual(len(cached['novel_structure']), 2)
        self.assertEqual(len(cached['character_relationships']), 1)
        
        # Verify most recent is first
        self.assertEqual(cached['novel_structure'][0]['file_path'], '/path/to/novel_structure.png')
    
    @patch('os.makedirs')
    @patch('os.path.exists')
    @patch('builtins.open')
    @patch('datetime.datetime')
    def test_use_cached_visualization(self, mock_datetime, mock_open, mock_exists, mock_makedirs):
        """Test using cached visualization."""
        # Configure mock datetime
        mock_now = MagicMock()
        mock_now.isoformat.return_value = '2023-01-01T12:30:00'
        mock_datetime.now.return_value = mock_now
        mock_datetime.fromisoformat.return_value = mock_now
        
        # Configure mock visualizer
        self.mock_visualizer.get_visualization_history.return_value = [
            {
                'visualization_type': 'novel_structure',
                'file_path': '/path/to/novel_structure.png',
                'creation_time': '2023-01-01T12:00:00'
            }
        ]
        
        # Test with recent cache
        mock_now.return_value = 1000  # Mock seconds for age calculation
        cached_path = self.dashboard_generator.use_cached_visualization('novel_structure', 3600)
        self.assertEqual(cached_path, '/path/to/novel_structure.png')
        
        # Test with old cache
        mock_now.return_value = 5000  # Mock seconds for age calculation (older than max_age)
        cached_path = self.dashboard_generator.use_cached_visualization('novel_structure', 1000)
        self.assertIsNone(cached_path)
        
        # Test with non-existent type
        cached_path = self.dashboard_generator.use_cached_visualization('non_existent', 3600)
        self.assertIsNone(cached_path)
    
    @patch('os.makedirs')
    @patch('os.path.exists')
    @patch('builtins.open')
    def test_template_creation(self, mock_open, mock_exists, mock_makedirs):
        """Test template creation."""
        # Configure mocks
        mock_exists.return_value = False
        
        # Test grid template
        template = self.dashboard_generator._get_dashboard_template('grid')
        self.assertIn('dashboard-grid', template)
        mock_open.assert_called()
        
        # Reset mocks
        mock_open.reset_mock()
        
        # Test tabs template
        template = self.dashboard_generator._get_dashboard_template('tabs')
        self.assertIn('tabcontent', template)
        mock_open.assert_called()
        
        # Reset mocks
        mock_open.reset_mock()
        
        # Test flow template
        template = self.dashboard_generator._get_dashboard_template('flow')
        self.assertIn('dashboard-flow', template)
        mock_open.assert_called()
        
        # Test invalid layout (should default to grid)
        mock_open.reset_mock()
        template = self.dashboard_generator._get_dashboard_template('invalid')
        self.assertIn('dashboard-grid', template)
        mock_open.assert_called()


if __name__ == '__main__':
    unittest.main()    
    @patch('os.makedirs')
    @patch('os.path.exists')
    @patch('builtins.open')
    @patch('shutil.copy2')
    def test_generate_visualizations_with_caching(self, mock_copy, mock_open, mock_exists, mock_makedirs):
        """Test visualization generation with caching."""
        # Configure mocks
        mock_exists.return_value = True
        
        # Configure use_cached_visualization to return a path for novel_structure
        with patch.object(self.dashboard_generator, 'use_cached_visualization') as mock_use_cache:
            mock_use_cache.side_effect = lambda viz_type, _: '/path/to/cached.png' if viz_type == 'novel_structure' else None
            
            # Create options
            options = DashboardOptions(
                visualizations=['novel_structure', 'character_relationships']
            )
            
            # Create output directory
            output_dir = '/path/to/output'
            
            # Generate visualizations
            results = self.dashboard_generator._generate_visualizations(options, output_dir)
            
            # Verify results
            self.assertEqual(len(results), 2)
            
            # Verify that novel_structure was cached and character_relationships was generated
            mock_copy.assert_called()
            self.mock_visualizer.visualize_novel_structure.assert_not_called()
            self.mock_visualizer.visualize_character_relationships.assert_called_once()
    
    @patch('os.makedirs')
    @patch('os.path.exists')
    @patch('builtins.open')
    def test_generate_dashboard_with_error(self, mock_open, mock_exists, mock_makedirs):
        """Test dashboard generation with an error in one visualization."""
        # Configure mocks
        mock_exists.return_value = False
        
        # Make one visualization method raise an error
        self.mock_visualizer.visualize_timeline.side_effect = Exception("Test error")
        
        # Create options
        options = DashboardOptions(
            visualizations=['novel_structure', 'timeline', 'character_relationships']
        )
        
        # Generate dashboard
        result = self.dashboard_generator.generate_dashboard(options)
        
        # Verify result still contains the successful visualizations
        self.assertIsInstance(result, DashboardVisualizationResult)
        self.assertEqual(len(result.component_results), 2)  # Only novel_structure and character_relationships
        
        # Verify visualization types in results
        viz_types = [r.visualization_type for r in result.component_results]
        self.assertIn('novel_structure', viz_types)
        self.assertIn('character_relationships', viz_types)
        self.assertNotIn('timeline', viz_types)
    
    @patch('os.makedirs')
    @patch('os.path.exists')
    @patch('builtins.open')
    @patch('time.time')
    def test_dashboard_performance(self, mock_time, mock_open, mock_exists, mock_makedirs):
        """Test dashboard generation performance."""
        # Configure mocks
        mock_exists.return_value = False
        
        # Set up time mock to simulate elapsed time
        mock_time.side_effect = [0, 0.1, 0.2, 0.3, 0.4, 0.5]  # Start time and 5 visualization times
        
        # Create options with all visualizations
        options = DashboardOptions(
            visualizations=['novel_structure', 'character_relationships', 'timeline', 
                           'world_map', 'character_arcs', 'theme_analysis']
        )
        
        # Generate dashboard
        with patch('time.time', mock_time):
            result = self.dashboard_generator.generate_dashboard(options)
        
        # Verify result contains all visualizations
        self.assertEqual(len(result.component_results), 6)
        
        # In a real performance test, we would assert that the time is below a threshold
        # Here we're just testing the mechanism works
        self.assertIsInstance(result, DashboardVisualizationResult)
    
    @patch('os.makedirs')
    @patch('os.path.exists')
    @patch('builtins.open')
    def test_empty_dashboard(self, mock_open, mock_exists, mock_makedirs):
        """Test generating a dashboard with no visualizations."""
        # Configure mocks
        mock_exists.return_value = False
        
        # Create options with no visualizations
        options = DashboardOptions(visualizations=[])
        
        # Generate dashboard
        result = self.dashboard_generator.generate_dashboard(options)
        
        # Verify result has no components
        self.assertEqual(len(result.component_results), 0)
        self.assertIsInstance(result, DashboardVisualizationResult)