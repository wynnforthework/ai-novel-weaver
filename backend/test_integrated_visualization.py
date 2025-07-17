"""
Integration tests for the visualization module.
"""

import os
import sys
import unittest
from unittest.mock import MagicMock, patch

# Add the parent directory to the path so we can import the app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.app.core.visualization.novel_visualizer import NovelVisualizer
from backend.app.core.visualization.base import VisualizationResult


class TestIntegratedVisualization(unittest.TestCase):
    """Integration tests for the visualization module."""
    
    @patch('os.makedirs')
    @patch('builtins.open')
    def test_full_visualization_workflow(self, mock_open, mock_makedirs):
        """Test a full visualization workflow."""
        # Create a visualizer
        visualizer = NovelVisualizer(123)
        
        # Generate all visualizations
        structure_result = visualizer.visualize_novel_structure()
        character_result = visualizer.visualize_character_relationships()
        timeline_result = visualizer.visualize_timeline()
        world_map_result = visualizer.visualize_world_map()
        character_arcs_result = visualizer.visualize_character_arcs()
        theme_result = visualizer.visualize_theme_analysis()
        
        # Generate dashboard
        dashboard_result = visualizer.generate_dashboard()
        
        # Export a visualization
        export_path = visualizer.export_visualization('novel_structure', 'pdf')
        
        # Verify results
        self.assertIsInstance(structure_result, VisualizationResult)
        self.assertIsInstance(character_result, VisualizationResult)
        self.assertIsInstance(timeline_result, VisualizationResult)
        self.assertIsInstance(world_map_result, VisualizationResult)
        self.assertIsInstance(character_arcs_result, VisualizationResult)
        self.assertIsInstance(theme_result, VisualizationResult)
        self.assertIsInstance(dashboard_result, VisualizationResult)
        self.assertIsNotNone(export_path)


if __name__ == '__main__':
    unittest.main()