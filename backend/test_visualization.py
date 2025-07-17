"""
Unit tests for the visualization module.
"""

import os
import sys
import unittest
from unittest.mock import MagicMock, patch

# Add the parent directory to the path so we can import the app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.app.core.visualization.base import (
    VisualizationOptions, 
    VisualizationResult, 
    DataProvider, 
    BaseVisualizer,
    VisualizationError
)
from backend.app.core.visualization.novel_visualizer import NovelVisualizer
from backend.app.core.visualization.options import (
    NovelStructureOptions,
    CharacterRelationshipOptions,
    TimelineOptions,
    WorldMapOptions,
    CharacterArcOptions,
    ThemeAnalysisOptions,
    DashboardOptions
)
from backend.app.core.visualization.data_providers import (
    NovelStructureDataProvider,
    CharacterRelationshipDataProvider,
    TimelineDataProvider,
    WorldMapDataProvider,
    CharacterArcDataProvider,
    ThemeAnalysisDataProvider
)
from backend.app.core.visualization.visualizers import (
    NovelStructureVisualizer,
    CharacterRelationshipVisualizer,
    TimelineVisualizer,
    WorldMapVisualizer,
    CharacterArcVisualizer,
    ThemeAnalysisVisualizer
)
from backend.app.core.visualization.results import (
    ImageVisualizationResult
)


class TestVisualizationOptions(unittest.TestCase):
    """Test the VisualizationOptions class."""
    
    def test_initialization(self):
        """Test initialization with default values."""
        options = VisualizationOptions()
        self.assertEqual(options.width, 800)
        self.assertEqual(options.height, 600)
        self.assertEqual(options.theme, 'default')
        self.assertTrue(options.interactive)
        self.assertEqual(options.output_format, 'png')
        self.assertEqual(options.dpi, 100)
    
    def test_initialization_with_custom_values(self):
        """Test initialization with custom values."""
        options = VisualizationOptions(
            width=1200,
            height=800,
            theme='dark',
            interactive=False,
            output_format='svg',
            dpi=300
        )
        self.assertEqual(options.width, 1200)
        self.assertEqual(options.height, 800)
        self.assertEqual(options.theme, 'dark')
        self.assertFalse(options.interactive)
        self.assertEqual(options.output_format, 'svg')
        self.assertEqual(options.dpi, 300)
    
    def test_to_dict(self):
        """Test conversion to dictionary."""
        options = VisualizationOptions(
            width=1200,
            height=800,
            theme='dark',
            interactive=False,
            output_format='svg',
            dpi=300
        )
        options_dict = options.to_dict()
        self.assertEqual(options_dict['width'], 1200)
        self.assertEqual(options_dict['height'], 800)
        self.assertEqual(options_dict['theme'], 'dark')
        self.assertFalse(options_dict['interactive'])
        self.assertEqual(options_dict['output_format'], 'svg')
        self.assertEqual(options_dict['dpi'], 300)
    
    def test_from_dict(self):
        """Test creation from dictionary."""
        options_dict = {
            'width': 1200,
            'height': 800,
            'theme': 'dark',
            'interactive': False,
            'output_format': 'svg',
            'dpi': 300
        }
        options = VisualizationOptions.from_dict(options_dict)
        self.assertEqual(options.width, 1200)
        self.assertEqual(options.height, 800)
        self.assertEqual(options.theme, 'dark')
        self.assertFalse(options.interactive)
        self.assertEqual(options.output_format, 'svg')
        self.assertEqual(options.dpi, 300)


class TestVisualizationResult(unittest.TestCase):
    """Test the VisualizationResult class."""
    
    def test_initialization(self):
        """Test initialization."""
        result = VisualizationResult(
            file_path='/path/to/visualization.png',
            format='png',
            visualization_type='novel_structure'
        )
        self.assertEqual(result.file_path, '/path/to/visualization.png')
        self.assertEqual(result.format, 'png')
        self.assertEqual(result.visualization_type, 'novel_structure')
        self.assertIsNotNone(result.creation_time)
        self.assertEqual(result.metadata, {})
    
    def test_initialization_with_metadata(self):
        """Test initialization with metadata."""
        metadata = {'novel_id': 123, 'chapter_count': 10}
        result = VisualizationResult(
            file_path='/path/to/visualization.png',
            format='png',
            visualization_type='novel_structure',
            metadata=metadata
        )
        self.assertEqual(result.metadata, metadata)
    
    def test_to_dict(self):
        """Test conversion to dictionary."""
        metadata = {'novel_id': 123, 'chapter_count': 10}
        result = VisualizationResult(
            file_path='/path/to/visualization.png',
            format='png',
            visualization_type='novel_structure',
            metadata=metadata
        )
        result_dict = result.to_dict()
        self.assertEqual(result_dict['file_path'], '/path/to/visualization.png')
        self.assertEqual(result_dict['format'], 'png')
        self.assertEqual(result_dict['visualization_type'], 'novel_structure')
        self.assertIsNotNone(result_dict['creation_time'])
        self.assertEqual(result_dict['metadata'], metadata)
    
    def test_from_dict(self):
        """Test creation from dictionary."""
        metadata = {'novel_id': 123, 'chapter_count': 10}
        result_dict = {
            'file_path': '/path/to/visualization.png',
            'format': 'png',
            'visualization_type': 'novel_structure',
            'creation_time': '2023-01-01T12:00:00',
            'metadata': metadata
        }
        result = VisualizationResult.from_dict(result_dict)
        self.assertEqual(result.file_path, '/path/to/visualization.png')
        self.assertEqual(result.format, 'png')
        self.assertEqual(result.visualization_type, 'novel_structure')
        self.assertEqual(result.metadata, metadata)


class TestNovelVisualizer(unittest.TestCase):
    """Test the NovelVisualizer class."""
    
    @patch('os.makedirs')
    def test_initialization(self, mock_makedirs):
        """Test initialization."""
        visualizer = NovelVisualizer(123)
        self.assertEqual(visualizer.novel_id, 123)
        self.assertIsNotNone(visualizer.output_dir)
        mock_makedirs.assert_called_once()
    
    @patch('backend.app.core.visualization.novel_visualizer.NovelStructureDataProvider')
    @patch('backend.app.core.visualization.novel_visualizer.NovelStructureVisualizer')
    @patch('os.makedirs')
    def test_visualize_novel_structure(self, mock_makedirs, mock_visualizer_class, mock_data_provider_class):
        """Test novel structure visualization."""
        # Set up mocks
        mock_data_provider = MagicMock()
        mock_data_provider_class.return_value = mock_data_provider
        
        mock_visualizer = MagicMock()
        mock_visualizer_class.return_value = mock_visualizer
        
        mock_result = MagicMock()
        mock_result.visualization_type = 'novel_structure'
        mock_result.format = 'png'
        mock_result.metadata = {'novel_id': 123}
        mock_visualizer.save.return_value = mock_result
        
        # Create visualizer and call method
        visualizer = NovelVisualizer(123)
        result = visualizer.visualize_novel_structure()
        
        # Verify result
        self.assertEqual(result, mock_result)
        
        # Verify mocks were called correctly
        mock_data_provider_class.assert_called_once_with(123)
        mock_visualizer_class.assert_called_once_with(mock_data_provider)
        mock_visualizer.save.assert_called_once()
    
    @patch('os.makedirs')
    @patch('builtins.open')
    def test_visualize_character_relationships(self, mock_open, mock_makedirs):
        """Test character relationships visualization."""
        visualizer = NovelVisualizer(123)
        result = visualizer.visualize_character_relationships()
        self.assertIsInstance(result, VisualizationResult)
        self.assertEqual(result.visualization_type, 'character_relationships')
        self.assertEqual(result.format, 'png')
        self.assertEqual(result.metadata, {'novel_id': 123})
    
    @patch('os.makedirs')
    @patch('builtins.open')
    def test_visualize_timeline(self, mock_open, mock_makedirs):
        """Test timeline visualization."""
        visualizer = NovelVisualizer(123)
        result = visualizer.visualize_timeline()
        self.assertIsInstance(result, VisualizationResult)
        self.assertEqual(result.visualization_type, 'timeline')
        self.assertEqual(result.format, 'png')
        self.assertEqual(result.metadata, {'novel_id': 123})
    
    @patch('os.makedirs')
    @patch('builtins.open')
    def test_visualize_world_map(self, mock_open, mock_makedirs):
        """Test world map visualization."""
        visualizer = NovelVisualizer(123)
        result = visualizer.visualize_world_map()
        self.assertIsInstance(result, VisualizationResult)
        self.assertEqual(result.visualization_type, 'world_map')
        self.assertEqual(result.format, 'png')
        self.assertEqual(result.metadata, {'novel_id': 123})
    
    @patch('os.makedirs')
    @patch('builtins.open')
    def test_visualize_character_arcs(self, mock_open, mock_makedirs):
        """Test character arcs visualization."""
        visualizer = NovelVisualizer(123)
        result = visualizer.visualize_character_arcs()
        self.assertIsInstance(result, VisualizationResult)
        self.assertEqual(result.visualization_type, 'character_arcs')
        self.assertEqual(result.format, 'png')
        self.assertEqual(result.metadata, {'novel_id': 123})
    
    @patch('os.makedirs')
    @patch('builtins.open')
    def test_visualize_theme_analysis(self, mock_open, mock_makedirs):
        """Test theme analysis visualization."""
        visualizer = NovelVisualizer(123)
        result = visualizer.visualize_theme_analysis()
        self.assertIsInstance(result, VisualizationResult)
        self.assertEqual(result.visualization_type, 'theme_analysis')
        self.assertEqual(result.format, 'png')
        self.assertEqual(result.metadata, {'novel_id': 123})
    
    @patch('os.makedirs')
    @patch('builtins.open')
    def test_generate_dashboard(self, mock_open, mock_makedirs):
        """Test dashboard generation."""
        visualizer = NovelVisualizer(123)
        result = visualizer.generate_dashboard()
        self.assertIsInstance(result, VisualizationResult)
        self.assertEqual(result.visualization_type, 'dashboard')
        self.assertEqual(result.format, 'html')
        self.assertEqual(result.metadata, {'novel_id': 123})
    
    @patch('os.makedirs')
    @patch('builtins.open')
    def test_export_visualization(self, mock_open, mock_makedirs):
        """Test visualization export."""
        visualizer = NovelVisualizer(123)
        path = visualizer.export_visualization('novel_structure', 'pdf')
        self.assertIsNotNone(path)
        mock_open.assert_called_once()


class TestSpecificOptions(unittest.TestCase):
    """Test the specific options classes."""
    
    def test_novel_structure_options(self):
        """Test NovelStructureOptions."""
        options = NovelStructureOptions(
            width=1200,
            height=800,
            show_word_count=False,
            show_status=True,
            expand_chapters=True
        )
        self.assertEqual(options.width, 1200)
        self.assertEqual(options.height, 800)
        self.assertFalse(options.show_word_count)
        self.assertTrue(options.show_status)
        self.assertTrue(options.expand_chapters)
        
        # Test to_dict and from_dict
        options_dict = options.to_dict()
        new_options = NovelStructureOptions.from_dict(options_dict)
        self.assertEqual(new_options.width, 1200)
        self.assertEqual(new_options.height, 800)
        self.assertFalse(new_options.show_word_count)
        self.assertTrue(new_options.show_status)
        self.assertTrue(new_options.expand_chapters)
    
    def test_character_relationship_options(self):
        """Test CharacterRelationshipOptions."""
        options = CharacterRelationshipOptions(
            width=1200,
            height=800,
            show_labels=False,
            filter_relationship_types=['family', 'friend'],
            filter_characters=['John', 'Jane'],
            layout_algorithm='circular'
        )
        self.assertEqual(options.width, 1200)
        self.assertEqual(options.height, 800)
        self.assertFalse(options.show_labels)
        self.assertEqual(options.filter_relationship_types, ['family', 'friend'])
        self.assertEqual(options.filter_characters, ['John', 'Jane'])
        self.assertEqual(options.layout_algorithm, 'circular')
        
        # Test to_dict and from_dict
        options_dict = options.to_dict()
        new_options = CharacterRelationshipOptions.from_dict(options_dict)
        self.assertEqual(new_options.width, 1200)
        self.assertEqual(new_options.height, 800)
        self.assertFalse(new_options.show_labels)
        self.assertEqual(new_options.filter_relationship_types, ['family', 'friend'])
        self.assertEqual(new_options.filter_characters, ['John', 'Jane'])
        self.assertEqual(new_options.layout_algorithm, 'circular')


if __name__ == '__main__':
    unittest.main()
class T
estNovelStructureVisualizer(unittest.TestCase):
    """Test the NovelStructureVisualizer class."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create a mock data provider
        self.mock_data_provider = MagicMock(spec=NovelStructureDataProvider)
        self.mock_data_provider.novel_id = 123
        
        # Create sample data
        self.sample_data = {
            'novel': {
                'id': 123,
                'title': 'Test Novel',
                'author': 'Test Author',
                'language': 'English',
                'genre': 'Fantasy',
                'target_audience': 'Young Adult',
                'description': 'A test novel',
            },
            'arcs': [
                {
                    'id': 1,
                    'title': 'Arc 1',
                    'description': 'First arc',
                    'order': 1,
                    'chapters': [
                        {
                            'id': 1,
                            'title': 'Chapter 1',
                            'summary': 'First chapter',
                            'chapter_number': 1,
                            'word_count': 1000,
                            'status': 'completed',
                            'arc_id': 1,
                        },
                        {
                            'id': 2,
                            'title': 'Chapter 2',
                            'summary': 'Second chapter',
                            'chapter_number': 2,
                            'word_count': 1200,
                            'status': 'in_progress',
                            'arc_id': 1,
                        }
                    ]
                },
                {
                    'id': 2,
                    'title': 'Arc 2',
                    'description': 'Second arc',
                    'order': 2,
                    'chapters': [
                        {
                            'id': 3,
                            'title': 'Chapter 3',
                            'summary': 'Third chapter',
                            'chapter_number': 3,
                            'word_count': 1100,
                            'status': 'draft',
                            'arc_id': 2,
                        }
                    ]
                }
            ],
            'chapters': [
                {
                    'id': 1,
                    'title': 'Chapter 1',
                    'summary': 'First chapter',
                    'chapter_number': 1,
                    'word_count': 1000,
                    'status': 'completed',
                    'arc_id': 1,
                },
                {
                    'id': 2,
                    'title': 'Chapter 2',
                    'summary': 'Second chapter',
                    'chapter_number': 2,
                    'word_count': 1200,
                    'status': 'in_progress',
                    'arc_id': 1,
                },
                {
                    'id': 3,
                    'title': 'Chapter 3',
                    'summary': 'Third chapter',
                    'chapter_number': 3,
                    'word_count': 1100,
                    'status': 'draft',
                    'arc_id': 2,
                }
            ],
            'metadata': {
                'arc_count': 2,
                'chapter_count': 3,
                'retrieved_at': '2023-01-01T12:00:00'
            }
        }
        
        # Configure the mock data provider
        self.mock_data_provider.get_data.return_value = self.sample_data
        
        # Create the visualizer
        self.visualizer = NovelStructureVisualizer(self.mock_data_provider)
    
    @patch('matplotlib.pyplot.Figure.savefig')
    @patch('matplotlib.pyplot.subplots')
    def test_render(self, mock_subplots, mock_savefig):
        """Test rendering the visualization."""
        # Set up mock figure and axes
        mock_fig = MagicMock()
        mock_ax = MagicMock()
        mock_subplots.return_value = (mock_fig, mock_ax)
        
        # Create options
        options = NovelStructureOptions(
            width=800,
            height=600,
            show_word_count=True,
            show_status=True,
            expand_chapters=True
        )
        
        # Call render
        result = self.visualizer.render(options)
        
        # Verify result
        self.assertEqual(result, mock_fig)
        
        # Verify mocks were called correctly
        mock_subplots.assert_called_once()
        self.mock_data_provider.get_data.assert_called_once()
        
        # Verify that the figure was configured
        mock_fig.suptitle.assert_called_once_with(
            "Novel Structure: Test Novel", 
            fontsize=16, 
            fontweight='bold'
        )
        mock_ax.set_xlim.assert_called_once_with(0, 1)
        mock_ax.set_ylim.assert_called_once_with(0, 1)
        mock_ax.axis.assert_called_once_with('off')
    
    @patch('matplotlib.pyplot.Figure.savefig')
    @patch('matplotlib.pyplot.subplots')
    @patch('matplotlib.pyplot.close')
    def test_save(self, mock_close, mock_subplots, mock_savefig):
        """Test saving the visualization."""
        # Set up mock figure and axes
        mock_fig = MagicMock()
        mock_ax = MagicMock()
        mock_subplots.return_value = (mock_fig, mock_ax)
        
        # Create options
        options = NovelStructureOptions(
            width=800,
            height=600,
            output_format='png',
            dpi=100
        )
        
        # Call save
        result = self.visualizer.save('test.png', options)
        
        # Verify result
        self.assertIsInstance(result, ImageVisualizationResult)
        self.assertEqual(result.file_path, 'test.png')
        self.assertEqual(result.format, 'png')
        self.assertEqual(result.visualization_type, 'novel_structure')
        self.assertEqual(result.width, 800)
        self.assertEqual(result.height, 600)
        self.assertEqual(result.dpi, 100)
        
        # Verify mocks were called correctly
        mock_savefig.assert_called_once_with('test.png', dpi=100, format='png')
        mock_close.assert_called_once_with(mock_fig)
    
    def test_calculate_layout(self):
        """Test layout calculation."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Create options for different aspect ratios
        landscape_options = NovelStructureOptions(width=1000, height=600)
        portrait_options = NovelStructureOptions(width=600, height=1000)
        small_options = NovelStructureOptions(width=300, height=300)
        
        # Test landscape layout
        self.visualizer._calculate_layout(mock_ax, self.sample_data['arcs'], self.sample_data['chapters'], landscape_options)
        self.assertGreater(self.visualizer.arc_height, 0)
        self.assertGreater(self.visualizer.arc_spacing, 0)
        self.assertFalse(hasattr(self.visualizer, 'small_visualization') and self.visualizer.small_visualization)
        
        # Test portrait layout
        self.visualizer._calculate_layout(mock_ax, self.sample_data['arcs'], self.sample_data['chapters'], portrait_options)
        self.assertGreater(self.visualizer.arc_height, 0)
        self.assertGreater(self.visualizer.arc_spacing, 0)
        self.assertFalse(hasattr(self.visualizer, 'small_visualization') and self.visualizer.small_visualization)
        
        # Test small layout
        self.visualizer._calculate_layout(mock_ax, self.sample_data['arcs'], self.sample_data['chapters'], small_options)
        self.assertGreater(self.visualizer.arc_height, 0)
        self.assertGreater(self.visualizer.arc_spacing, 0)
        self.assertTrue(hasattr(self.visualizer, 'small_visualization') and self.visualizer.small_visualization)
    
    def test_draw_structure(self):
        """Test structure drawing."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Create options
        options = NovelStructureOptions(
            width=800,
            height=600,
            show_word_count=True,
            show_status=True,
            expand_chapters=True
        )
        
        # Set up layout
        self.visualizer._calculate_layout(mock_ax, self.sample_data['arcs'], self.sample_data['chapters'], options)
        
        # Call draw_structure
        self.visualizer._draw_structure(mock_ax, self.sample_data['novel'], self.sample_data['arcs'], self.sample_data['chapters'], options)
        
        # Verify that text and patches were added
        self.assertGreater(mock_ax.text.call_count, 0)
        self.assertGreater(mock_ax.add_patch.call_count, 0)
    
    def test_draw_chapters(self):
        """Test chapter drawing."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Create options
        options = NovelStructureOptions(
            width=800,
            height=600,
            show_word_count=True,
            show_status=True
        )
        
        # Set up layout
        self.visualizer._calculate_layout(mock_ax, self.sample_data['arcs'], self.sample_data['chapters'], options)
        
        # Call draw_chapters
        self.visualizer._draw_chapters(mock_ax, self.sample_data['arcs'][0]['chapters'], 0.5, options)
        
        # Verify that text and patches were added
        self.assertGreater(mock_ax.text.call_count, 0)
        self.assertGreater(mock_ax.add_patch.call_count, 0)
    
    def test_draw_chapters_grid(self):
        """Test chapter grid drawing."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Create options
        options = NovelStructureOptions(
            width=800,
            height=600,
            show_word_count=True,
            show_status=True
        )
        
        # Set up layout
        self.visualizer._calculate_layout(mock_ax, self.sample_data['arcs'], self.sample_data['chapters'], options)
        
        # Call draw_chapters_grid
        self.visualizer._draw_chapters_grid(mock_ax, self.sample_data['chapters'], 0.5, options)
        
        # Verify that text and patches were added
        self.assertGreater(mock_ax.text.call_count, 0)
        self.assertGreater(mock_ax.add_patch.call_count, 0)
    
    def test_add_legend(self):
        """Test legend addition."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Create options
        options = NovelStructureOptions(
            width=800,
            height=600,
            show_status=True
        )
        
        # Call add_legend
        self.visualizer._add_legend(mock_ax, options)
        
        # Verify that legend was added
        mock_ax.legend.assert_called_once()
        
        # Test with status disabled
        mock_ax.reset_mock()
        options.show_status = False
        self.visualizer._add_legend(mock_ax, options)
        
        # Verify that legend was not added
        mock_ax.legend.assert_not_called()
c
lass TestCharacterRelationshipVisualizer(unittest.TestCase):
    """Test the CharacterRelationshipVisualizer class."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create a mock data provider
        self.mock_data_provider = MagicMock(spec=CharacterRelationshipDataProvider)
        self.mock_data_provider.novel_id = 123
        
        # Create sample data
        self.sample_data = {
            'characters': [
                {
                    'id': 1,
                    'name': 'John Doe',
                    'role': 'protagonist',
                    'description': 'Main character',
                    'importance': 10,
                    'attributes': {'age': 25, 'gender': 'male'}
                },
                {
                    'id': 2,
                    'name': 'Jane Smith',
                    'role': 'supporting',
                    'description': 'Supporting character',
                    'importance': 7,
                    'attributes': {'age': 23, 'gender': 'female'}
                },
                {
                    'id': 3,
                    'name': 'Bob Wilson',
                    'role': 'antagonist',
                    'description': 'Main villain',
                    'importance': 9,
                    'attributes': {'age': 35, 'gender': 'male'}
                }
            ],
            'relationships': [
                {
                    'id': 1,
                    'source': 'John Doe',
                    'target': 'Jane Smith',
                    'type': 'friend',
                    'description': 'Close friends',
                    'strength': 8
                },
                {
                    'id': 2,
                    'source': 'John Doe',
                    'target': 'Bob Wilson',
                    'type': 'enemy',
                    'description': 'Bitter enemies',
                    'strength': 9
                },
                {
                    'id': 3,
                    'source': 'Jane Smith',
                    'target': 'Bob Wilson',
                    'type': 'family',
                    'description': 'Siblings',
                    'strength': 6
                }
            ],
            'metadata': {
                'character_count': 3,
                'relationship_count': 3,
                'retrieved_at': '2023-01-01T12:00:00'
            }
        }
        
        # Configure the mock data provider
        self.mock_data_provider.get_data.return_value = self.sample_data
        
        # Create the visualizer
        self.visualizer = CharacterRelationshipVisualizer(self.mock_data_provider)
    
    @patch('matplotlib.pyplot.Figure.savefig')
    @patch('matplotlib.pyplot.subplots')
    @patch('networkx.spring_layout')
    def test_render(self, mock_spring_layout, mock_subplots, mock_savefig):
        """Test rendering the visualization."""
        # Set up mock figure and axes
        mock_fig = MagicMock()
        mock_ax = MagicMock()
        mock_subplots.return_value = (mock_fig, mock_ax)
        
        # Mock the layout
        mock_spring_layout.return_value = {
            'John Doe': (0.0, 0.0),
            'Jane Smith': (1.0, 0.0),
            'Bob Wilson': (0.5, 1.0)
        }
        
        # Create options
        options = CharacterRelationshipOptions(
            width=800,
            height=600,
            show_labels=True,
            layout_algorithm='spring'
        )
        
        # Call render
        result = self.visualizer.render(options)
        
        # Verify result
        self.assertEqual(result, mock_fig)
        
        # Verify mocks were called correctly
        mock_subplots.assert_called_once()
        self.mock_data_provider.get_data.assert_called_once()
        
        # Verify that the figure was configured
        mock_fig.suptitle.assert_called_once_with(
            "Character Relationships", 
            fontsize=16, 
            fontweight='bold'
        )
        mock_ax.set_xlim.assert_called_once_with(-1.2, 1.2)
        mock_ax.set_ylim.assert_called_once_with(-1.2, 1.2)
        mock_ax.axis.assert_called_once_with('off')
    
    @patch('matplotlib.pyplot.Figure.savefig')
    @patch('matplotlib.pyplot.subplots')
    @patch('matplotlib.pyplot.close')
    @patch('networkx.spring_layout')
    def test_save(self, mock_spring_layout, mock_close, mock_subplots, mock_savefig):
        """Test saving the visualization."""
        # Set up mock figure and axes
        mock_fig = MagicMock()
        mock_ax = MagicMock()
        mock_subplots.return_value = (mock_fig, mock_ax)
        
        # Mock the layout
        mock_spring_layout.return_value = {
            'John Doe': (0.0, 0.0),
            'Jane Smith': (1.0, 0.0),
            'Bob Wilson': (0.5, 1.0)
        }
        
        # Create options
        options = CharacterRelationshipOptions(
            width=800,
            height=600,
            output_format='png',
            dpi=100
        )
        
        # Call save
        result = self.visualizer.save('test.png', options)
        
        # Verify result
        self.assertIsInstance(result, ImageVisualizationResult)
        self.assertEqual(result.file_path, 'test.png')
        self.assertEqual(result.format, 'png')
        self.assertEqual(result.visualization_type, 'character_relationships')
        self.assertEqual(result.width, 800)
        self.assertEqual(result.height, 600)
        self.assertEqual(result.dpi, 100)
        
        # Verify mocks were called correctly
        mock_savefig.assert_called_once_with('test.png', dpi=100, format='png')
        mock_close.assert_called_once_with(mock_fig)
    
    def test_create_network_graph(self):
        """Test network graph creation."""
        # Call create_network_graph
        G = self.visualizer._create_network_graph(
            self.sample_data['characters'], 
            self.sample_data['relationships']
        )
        
        # Verify graph structure
        self.assertEqual(len(G.nodes), 3)
        self.assertEqual(len(G.edges), 3)
        
        # Verify nodes
        self.assertIn('John Doe', G.nodes)
        self.assertIn('Jane Smith', G.nodes)
        self.assertIn('Bob Wilson', G.nodes)
        
        # Verify node attributes
        self.assertEqual(G.nodes['John Doe']['role'], 'protagonist')
        self.assertEqual(G.nodes['John Doe']['importance'], 10)
        
        # Verify edges
        self.assertTrue(G.has_edge('John Doe', 'Jane Smith'))
        self.assertTrue(G.has_edge('John Doe', 'Bob Wilson'))
        self.assertTrue(G.has_edge('Jane Smith', 'Bob Wilson'))
        
        # Verify edge attributes
        edge_data = G.get_edge_data('John Doe', 'Jane Smith')
        self.assertEqual(edge_data['type'], 'friend')
        self.assertEqual(edge_data['strength'], 8)
    
    def test_calculate_network_layout(self):
        """Test network layout calculation."""
        # Create a simple graph
        G = nx.Graph()
        G.add_node('A')
        G.add_node('B')
        G.add_edge('A', 'B')
        
        # Test different layout algorithms
        layout_algorithms = ['spring', 'circular', 'kamada_kawai', 'spectral', 'shell', 'spiral']
        
        for algorithm in layout_algorithms:
            options = CharacterRelationshipOptions(layout_algorithm=algorithm)
            pos = self.visualizer._calculate_network_layout(G, options)
            
            # Verify that positions were calculated
            self.assertIn('A', pos)
            self.assertIn('B', pos)
            self.assertEqual(len(pos['A']), 2)  # x, y coordinates
            self.assertEqual(len(pos['B']), 2)  # x, y coordinates
    
    @patch('networkx.draw_networkx_edges')
    @patch('networkx.draw_networkx_nodes')
    @patch('networkx.draw_networkx_labels')
    def test_draw_network(self, mock_draw_labels, mock_draw_nodes, mock_draw_edges):
        """Test network drawing."""
        # Create a simple graph
        G = nx.Graph()
        G.add_node('John Doe', role='protagonist', importance=10)
        G.add_node('Jane Smith', role='supporting', importance=7)
        G.add_edge('John Doe', 'Jane Smith', type='friend', strength=8)
        
        # Create mock axes
        mock_ax = MagicMock()
        
        # Create positions
        pos = {'John Doe': (0.0, 0.0), 'Jane Smith': (1.0, 0.0)}
        
        # Create options
        options = CharacterRelationshipOptions(show_labels=True)
        
        # Call draw_network
        self.visualizer._draw_network(
            mock_ax, G, pos, 
            self.sample_data['characters'], 
            self.sample_data['relationships'], 
            options
        )
        
        # Verify that drawing functions were called
        mock_draw_edges.assert_called_once()
        mock_draw_nodes.assert_called_once()
        mock_draw_labels.assert_called_once()
    
    def test_add_relationship_legend(self):
        """Test legend addition."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Create options
        options = CharacterRelationshipOptions()
        
        # Call add_relationship_legend
        self.visualizer._add_relationship_legend(mock_ax, self.sample_data['relationships'], options)
        
        # Verify that legend was added
        mock_ax.legend.assert_called_once()
    
    def test_render_with_no_characters(self):
        """Test rendering with no characters."""
        # Configure mock to return empty characters
        self.mock_data_provider.get_data.return_value = {
            'characters': [],
            'relationships': [],
            'metadata': {'character_count': 0, 'relationship_count': 0}
        }
        
        # Create options
        options = CharacterRelationshipOptions()
        
        # Call render and expect an error
        with self.assertRaises(VisualizationError):
            self.visualizer.render(options)
    
    def test_render_with_data_error(self):
        """Test rendering with data error."""
        # Configure mock to return error
        self.mock_data_provider.get_data.return_value = {'error': 'Test error'}
        
        # Create options
        options = CharacterRelationshipOptions()
        
        # Call render and expect an error
        with self.assertRaises(VisualizationError):
            self.visualizer.render(options)class T
estTimelineVisualizer(unittest.TestCase):
    """Test the TimelineVisualizer class."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create a mock data provider
        self.mock_data_provider = MagicMock(spec=TimelineDataProvider)
        self.mock_data_provider.novel_id = 123
        
        # Create sample data
        self.sample_data = {
            'timeline_items': [
                {
                    'id': 1,
                    'title': 'Chapter 1',
                    'type': 'chapter',
                    'chapter_number': 1,
                    'summary': 'First chapter',
                    'is_flashback': False,
                    'time_position': 1
                },
                {
                    'id': 2,
                    'title': 'Important Event',
                    'type': 'event',
                    'description': 'A key event',
                    'is_flashback': False,
                    'time_position': 1.5
                },
                {
                    'id': 3,
                    'title': 'Chapter 2',
                    'type': 'chapter',
                    'chapter_number': 2,
                    'summary': 'Second chapter',
                    'is_flashback': False,
                    'time_position': 2
                },
                {
                    'id': 4,
                    'title': 'Flashback',
                    'type': 'chapter',
                    'chapter_number': 3,
                    'summary': 'A flashback chapter',
                    'is_flashback': True,
                    'time_position': 3
                }
            ],
            'time_unit': 'chapter',
            'metadata': {
                'item_count': 4,
                'retrieved_at': '2023-01-01T12:00:00'
            }
        }
        
        # Configure the mock data provider
        self.mock_data_provider.get_data.return_value = self.sample_data
        
        # Create the visualizer
        self.visualizer = TimelineVisualizer(self.mock_data_provider)
    
    @patch('matplotlib.pyplot.Figure.savefig')
    @patch('matplotlib.pyplot.subplots')
    def test_render(self, mock_subplots, mock_savefig):
        """Test rendering the visualization."""
        # Set up mock figure and axes
        mock_fig = MagicMock()
        mock_ax = MagicMock()
        mock_subplots.return_value = (mock_fig, mock_ax)
        
        # Create options
        options = TimelineOptions(
            width=800,
            height=600,
            show_chapter_boundaries=True,
            highlight_flashbacks=True
        )
        
        # Call render
        result = self.visualizer.render(options)
        
        # Verify result
        self.assertEqual(result, mock_fig)
        
        # Verify mocks were called correctly
        mock_subplots.assert_called_once()
        self.mock_data_provider.get_data.assert_called_once()
        
        # Verify that the figure was configured
        mock_fig.suptitle.assert_called_once_with(
            "Story Timeline", 
            fontsize=16, 
            fontweight='bold'
        )
        mock_ax.set_xlim.assert_called_once_with(0, 1)
        mock_ax.set_ylim.assert_called_once_with(0, 1)
        mock_ax.axis.assert_called_once_with('off')    
   
 @patch('matplotlib.pyplot.Figure.savefig')
    @patch('matplotlib.pyplot.subplots')
    @patch('matplotlib.pyplot.close')
    def test_save(self, mock_close, mock_subplots, mock_savefig):
        """Test saving the visualization."""
        # Set up mock figure and axes
        mock_fig = MagicMock()
        mock_ax = MagicMock()
        mock_subplots.return_value = (mock_fig, mock_ax)
        
        # Create options
        options = TimelineOptions(
            width=800,
            height=600,
            output_format='png',
            dpi=100
        )
        
        # Call save
        result = self.visualizer.save('test.png', options)
        
        # Verify result
        self.assertIsInstance(result, ImageVisualizationResult)
        self.assertEqual(result.file_path, 'test.png')
        self.assertEqual(result.format, 'png')
        self.assertEqual(result.visualization_type, 'timeline')
        self.assertEqual(result.width, 800)
        self.assertEqual(result.height, 600)
        self.assertEqual(result.dpi, 100)
        
        # Verify mocks were called correctly
        mock_savefig.assert_called_once_with('test.png', dpi=100, format='png')
        mock_close.assert_called_once_with(mock_fig)
    
    def test_draw_timeline(self):
        """Test timeline drawing."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Create options
        options = TimelineOptions(
            show_chapter_boundaries=True,
            highlight_flashbacks=True
        )
        
        # Call draw_timeline
        self.visualizer._draw_timeline(
            mock_ax, 
            self.sample_data['timeline_items'], 
            self.sample_data['time_unit'], 
            options
        )
        
        # Verify that plot and text were called
        self.assertGreater(mock_ax.plot.call_count, 0)
        self.assertGreater(mock_ax.text.call_count, 0)
    
    def test_add_chapter_markers(self):
        """Test adding chapter markers."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Call add_chapter_markers
        self.visualizer._add_chapter_markers(
            mock_ax, 
            self.sample_data['timeline_items'], 
            1, 3, 0.4, 0.1, 0.5
        )
        
        # Verify that axvline was called
        mock_ax.axvline.assert_called()
    
    def test_add_legend(self):
        """Test legend addition."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Create options
        options = TimelineOptions(highlight_flashbacks=True)
        
        # Call add_legend
        self.visualizer._add_legend(mock_ax, self.sample_data['timeline_items'], options)
        
        # Verify that legend was added
        mock_ax.legend.assert_called_once()
    
    def test_render_with_no_items(self):
        """Test rendering with no timeline items."""
        # Configure mock to return empty timeline items
        self.mock_data_provider.get_data.return_value = {
            'timeline_items': [],
            'time_unit': 'chapter',
            'metadata': {'item_count': 0}
        }
        
        # Create options
        options = TimelineOptions()
        
        # Call render and expect an error
        with self.assertRaises(VisualizationError):
            self.visualizer.render(options)
    
    def test_render_with_data_error(self):
        """Test rendering with data error."""
        # Configure mock to return error
        self.mock_data_provider.get_data.return_value = {'error': 'Test error'}
        
        # Create options
        options = TimelineOptions()
        
        # Call render and expect an error
        with self.assertRaises(VisualizationError):
            self.visualizer.render(options)class TestWo
rldMapVisualizer(unittest.TestCase):
    """Test the WorldMapVisualizer class."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create a mock data provider
        self.mock_data_provider = MagicMock(spec=WorldMapDataProvider)
        self.mock_data_provider.novel_id = 123
        
        # Create sample data
        self.sample_data = {
            'locations': [
                {
                    'id': 1,
                    'name': 'Castle',
                    'description': 'The royal castle',
                    'importance': 10,
                    'x': 0.3,
                    'y': 0.7
                },
                {
                    'id': 2,
                    'name': 'Village',
                    'description': 'A small village',
                    'importance': 5,
                    'x': 0.6,
                    'y': 0.4
                },
                {
                    'id': 3,
                    'name': 'Forest',
                    'description': 'A dark forest',
                    'importance': 7,
                    'x': 0.8,
                    'y': 0.2
                }
            ],
            'paths': [
                {
                    'id': 1,
                    'source_id': 1,
                    'target_id': 2,
                    'type': 'road',
                    'description': 'Main road'
                },
                {
                    'id': 2,
                    'source_id': 2,
                    'target_id': 3,
                    'type': 'path',
                    'description': 'Forest path'
                }
            ],
            'regions': [
                {
                    'name': 'Kingdom',
                    'locations': [1, 2]
                },
                {
                    'name': 'Wilderness',
                    'locations': [3]
                }
            ],
            'world_properties': {
                'name': 'Test World',
                'description': 'A test fantasy world',
                'time_period': 'Medieval',
                'technology_level': 'Low',
                'magic_system': 'Elemental'
            },
            'metadata': {
                'location_count': 3,
                'path_count': 2,
                'region_count': 2,
                'retrieved_at': '2023-01-01T12:00:00'
            }
        }
        
        # Configure the mock data provider
        self.mock_data_provider.get_data.return_value = self.sample_data
        
        # Create the visualizer
        self.visualizer = WorldMapVisualizer(self.mock_data_provider)
    
    @patch('matplotlib.pyplot.Figure.savefig')
    @patch('matplotlib.pyplot.subplots')
    def test_render(self, mock_subplots, mock_savefig):
        """Test rendering the visualization."""
        # Set up mock figure and axes
        mock_fig = MagicMock()
        mock_ax = MagicMock()
        mock_subplots.return_value = (mock_fig, mock_ax)
        
        # Create options
        options = WorldMapOptions(
            width=800,
            height=600,
            show_locations=True,
            show_paths=True,
            show_regions=True
        )
        
        # Call render
        result = self.visualizer.render(options)
        
        # Verify result
        self.assertEqual(result, mock_fig)
        
        # Verify mocks were called correctly
        mock_subplots.assert_called_once()
        self.mock_data_provider.get_data.assert_called_once()
        
        # Verify that the figure was configured
        mock_fig.suptitle.assert_called_once_with(
            "Test World", 
            fontsize=16, 
            fontweight='bold'
        )
        mock_ax.set_xlim.assert_called_once_with(0, 1)
        mock_ax.set_ylim.assert_called_once_with(0, 1)
        mock_ax.axis.assert_called_once_with('off')   
 
    @patch('matplotlib.pyplot.Figure.savefig')
    @patch('matplotlib.pyplot.subplots')
    @patch('matplotlib.pyplot.close')
    def test_save(self, mock_close, mock_subplots, mock_savefig):
        """Test saving the visualization."""
        # Set up mock figure and axes
        mock_fig = MagicMock()
        mock_ax = MagicMock()
        mock_subplots.return_value = (mock_fig, mock_ax)
        
        # Create options
        options = WorldMapOptions(
            width=800,
            height=600,
            output_format='png',
            dpi=100
        )
        
        # Call save
        result = self.visualizer.save('test.png', options)
        
        # Verify result
        self.assertIsInstance(result, ImageVisualizationResult)
        self.assertEqual(result.file_path, 'test.png')
        self.assertEqual(result.format, 'png')
        self.assertEqual(result.visualization_type, 'world_map')
        self.assertEqual(result.width, 800)
        self.assertEqual(result.height, 600)
        self.assertEqual(result.dpi, 100)
        
        # Verify mocks were called correctly
        mock_savefig.assert_called_once_with('test.png', dpi=100, format='png')
        mock_close.assert_called_once_with(mock_fig)
    
    def test_draw_map(self):
        """Test map drawing."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Create options
        options = WorldMapOptions(
            show_locations=True,
            show_paths=True,
            show_regions=True
        )
        
        # Call draw_map
        self.visualizer._draw_map(
            mock_ax, 
            self.sample_data['locations'], 
            self.sample_data['paths'], 
            self.sample_data['regions'], 
            self.sample_data['world_properties'], 
            options
        )
        
        # Verify that text was called for the world description
        mock_ax.text.assert_called()
    
    @patch('matplotlib.pyplot.imshow')
    def test_draw_background_with_image(self, mock_imshow):
        """Test drawing background with image."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Create options with background image
        options = WorldMapOptions(
            background_image='test_image.png'
        )
        
        # Mock os.path.exists to return True
        with patch('os.path.exists', return_value=True):
            # Mock PIL.Image.open
            with patch('PIL.Image.open') as mock_open:
                # Call draw_background
                self.visualizer._draw_background(mock_ax, options)
                
                # Verify that Image.open was called
                mock_open.assert_called_once_with('test_image.png')
    
    def test_draw_background_without_image(self):
        """Test drawing background without image."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Create options without background image
        options = WorldMapOptions()
        
        # Call draw_background
        self.visualizer._draw_background(mock_ax, options)
        
        # Verify that plot was called for the border
        mock_ax.plot.assert_called()
    
    def test_draw_locations(self):
        """Test drawing locations."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Call draw_locations
        self.visualizer._draw_locations(mock_ax, self.sample_data['locations'])
        
        # Verify that scatter and text were called
        mock_ax.scatter.assert_called()
        mock_ax.text.assert_called()
    
    def test_draw_paths(self):
        """Test drawing paths."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Call draw_paths
        self.visualizer._draw_paths(mock_ax, self.sample_data['paths'], self.sample_data['locations'])
        
        # Verify that plot was called
        mock_ax.plot.assert_called()
    
    @patch('scipy.spatial.ConvexHull')
    def test_draw_regions(self, mock_convex_hull):
        """Test drawing regions."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Mock ConvexHull to return a hull with vertices [0, 1, 2]
        mock_hull = MagicMock()
        mock_hull.vertices = [0, 1, 2]
        mock_convex_hull.return_value = mock_hull
        
        # Call draw_regions
        self.visualizer._draw_regions(mock_ax, self.sample_data['regions'], self.sample_data['locations'])
        
        # Verify that fill and text were called
        mock_ax.fill.assert_called()
        mock_ax.text.assert_called()
    
    def test_add_legend(self):
        """Test legend addition."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Create options
        options = WorldMapOptions(
            show_locations=True,
            show_paths=True,
            show_regions=True
        )
        
        # Call add_legend
        self.visualizer._add_legend(
            mock_ax, 
            self.sample_data['locations'], 
            self.sample_data['paths'], 
            self.sample_data['regions'], 
            options
        )
        
        # Verify that legend was added
        mock_ax.legend.assert_called_once()
    
    def test_render_with_no_locations(self):
        """Test rendering with no locations."""
        # Configure mock to return empty locations
        self.mock_data_provider.get_data.return_value = {
            'locations': [],
            'paths': [],
            'regions': [],
            'world_properties': {'name': 'Empty World'},
            'metadata': {'location_count': 0, 'path_count': 0, 'region_count': 0}
        }
        
        # Create options
        options = WorldMapOptions()
        
        # Call render and expect an error
        with self.assertRaises(VisualizationError):
            self.visualizer.render(options)
    
    def test_render_with_data_error(self):
        """Test rendering with data error."""
        # Configure mock to return error
        self.mock_data_provider.get_data.return_value = {'error': 'Test error'}
        
        # Create options
        options = WorldMapOptions()
        
        # Call render and expect an error
        with self.assertRaises(VisualizationError):
            self.visualizer.render(options)    
   
 @patch('matplotlib.pyplot.Figure.savefig')
    @patch('matplotlib.pyplot.subplots')
    @patch('matplotlib.pyplot.close')
    def test_save(self, mock_close, mock_subplots, mock_savefig):
        """Test saving the visualization."""
        # Set up mock figure and axes
        mock_fig = MagicMock()
        mock_ax = MagicMock()
        mock_subplots.return_value = (mock_fig, mock_ax)
        
        # Create options
        options = WorldMapOptions(
            width=800,
            height=600,
            output_format='png',
            dpi=100
        )
        
        # Call save
        result = self.visualizer.save('test.png', options)
        
        # Verify result
        self.assertIsInstance(result, ImageVisualizationResult)
        self.assertEqual(result.file_path, 'test.png')
        self.assertEqual(result.format, 'png')
        self.assertEqual(result.visualization_type, 'world_map')
        self.assertEqual(result.width, 800)
        self.assertEqual(result.height, 600)
        self.assertEqual(result.dpi, 100)
        
        # Verify mocks were called correctly
        mock_savefig.assert_called_once_with('test.png', dpi=100, format='png')
        mock_close.assert_called_once_with(mock_fig)
    
    def test_draw_map(self):
        """Test map drawing."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Create options
        options = WorldMapOptions(
            show_locations=True,
            show_paths=True,
            show_regions=True
        )
        
        # Call draw_map
        self.visualizer._draw_map(
            mock_ax, 
            self.sample_data['locations'], 
            self.sample_data['paths'], 
            self.sample_data['regions'], 
            self.sample_data['world_properties'], 
            options
        )
        
        # Verify that text was called (for world description)
        mock_ax.text.assert_called()
    
    @patch('matplotlib.pyplot.imshow')
    def test_draw_background_with_image(self, mock_imshow):
        """Test drawing background with image."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Create options with background image
        options = WorldMapOptions(
            background_image='test_image.png'
        )
        
        # Mock os.path.exists to return True
        with patch('os.path.exists', return_value=True):
            # Mock PIL.Image.open
            with patch('PIL.Image.open') as mock_open:
                # Call draw_background
                self.visualizer._draw_background(mock_ax, options)
                
                # Verify that Image.open was called
                mock_open.assert_called_once_with('test_image.png')
    
    def test_draw_background_without_image(self):
        """Test drawing background without image."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Create options without background image
        options = WorldMapOptions()
        
        # Call draw_background
        self.visualizer._draw_background(mock_ax, options)
        
        # Verify that plot was called (for border)
        mock_ax.plot.assert_called()
    
    def test_draw_locations(self):
        """Test drawing locations."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Call draw_locations
        self.visualizer._draw_locations(mock_ax, self.sample_data['locations'])
        
        # Verify that scatter and text were called
        self.assertEqual(mock_ax.scatter.call_count, len(self.sample_data['locations']))
        self.assertEqual(mock_ax.text.call_count, len(self.sample_data['locations']))
    
    def test_draw_paths(self):
        """Test drawing paths."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Call draw_paths
        self.visualizer._draw_paths(mock_ax, self.sample_data['paths'], self.sample_data['locations'])
        
        # Verify that plot was called for each path
        self.assertEqual(mock_ax.plot.call_count, len(self.sample_data['paths']))
    
    @patch('scipy.spatial.ConvexHull')
    def test_draw_regions(self, mock_convex_hull):
        """Test drawing regions."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Mock ConvexHull to return a hull with vertices [0, 1, 2]
        mock_hull = MagicMock()
        mock_hull.vertices = [0, 1, 2]
        mock_convex_hull.return_value = mock_hull
        
        # Call draw_regions
        self.visualizer._draw_regions(mock_ax, self.sample_data['regions'], self.sample_data['locations'])
        
        # Verify that fill and text were called
        mock_ax.fill.assert_called()
        mock_ax.text.assert_called()
    
    def test_add_legend(self):
        """Test legend addition."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Create options
        options = WorldMapOptions(
            show_locations=True,
            show_paths=True,
            show_regions=True
        )
        
        # Call add_legend
        self.visualizer._add_legend(
            mock_ax, 
            self.sample_data['locations'], 
            self.sample_data['paths'], 
            self.sample_data['regions'], 
            options
        )
        
        # Verify that legend was added
        mock_ax.legend.assert_called_once()
    
    def test_render_with_no_locations(self):
        """Test rendering with no locations."""
        # Configure mock to return empty locations
        self.mock_data_provider.get_data.return_value = {
            'locations': [],
            'paths': [],
            'regions': [],
            'world_properties': {'name': 'Empty World'},
            'metadata': {'location_count': 0, 'path_count': 0, 'region_count': 0}
        }
        
        # Create options
        options = WorldMapOptions()
        
        # Call render and expect an error
        with self.assertRaises(VisualizationError):
            self.visualizer.render(options)
    
    def test_render_with_data_error(self):
        """Test rendering with data error."""
        # Configure mock to return error
        self.mock_data_provider.get_data.return_value = {'error': 'Test error'}
        
        # Create options
        options = WorldMapOptions()
        
        # Call render and expect an error
        with self.assertRaises(VisualizationError):
            self.visualizer.render(options)class Test
CharacterArcVisualizer(unittest.TestCase):
    """Test the CharacterArcVisualizer class."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create a mock data provider
        self.mock_data_provider = MagicMock(spec=CharacterArcDataProvider)
        self.mock_data_provider.novel_id = 123
        
        # Create sample data
        self.sample_data = {
            'characters': [
                {
                    'id': 1,
                    'name': 'Hero',
                    'role': 'protagonist',
                    'importance': 10,
                    'development': [
                        {
                            'chapter_id': 1,
                            'chapter_number': 1,
                            'metrics': {'emotional_state': 0.3, 'power': 0.2, 'morality': 0.7}
                        },
                        {
                            'chapter_id': 2,
                            'chapter_number': 2,
                            'metrics': {'emotional_state': 0.5, 'power': 0.4, 'morality': 0.6}
                        },
                        {
                            'chapter_id': 3,
                            'chapter_number': 3,
                            'metrics': {'emotional_state': 0.7, 'power': 0.6, 'morality': 0.8}
                        }
                    ]
                },
                {
                    'id': 2,
                    'name': 'Villain',
                    'role': 'antagonist',
                    'importance': 8,
                    'development': [
                        {
                            'chapter_id': 1,
                            'chapter_number': 1,
                            'metrics': {'emotional_state': 0.8, 'power': 0.9, 'morality': 0.2}
                        },
                        {
                            'chapter_id': 2,
                            'chapter_number': 2,
                            'metrics': {'emotional_state': 0.7, 'power': 0.8, 'morality': 0.3}
                        },
                        {
                            'chapter_id': 3,
                            'chapter_number': 3,
                            'metrics': {'emotional_state': 0.5, 'power': 0.7, 'morality': 0.1}
                        }
                    ]
                }
            ],
            'chapters': [
                {'id': 1, 'number': 1, 'title': 'Chapter 1'},
                {'id': 2, 'number': 2, 'title': 'Chapter 2'},
                {'id': 3, 'number': 3, 'title': 'Chapter 3'}
            ],
            'metrics': ['emotional_state', 'power', 'morality'],
            'metadata': {
                'character_count': 2,
                'chapter_count': 3,
                'retrieved_at': '2023-01-01T12:00:00'
            }
        }
        
        # Configure the mock data provider
        self.mock_data_provider.get_data.return_value = self.sample_data
        
        # Create the visualizer
        self.visualizer = CharacterArcVisualizer(self.mock_data_provider)
    
    @patch('matplotlib.pyplot.Figure.savefig')
    @patch('matplotlib.pyplot.subplots')
    def test_render_single_metric(self, mock_subplots, mock_savefig):
        """Test rendering the visualization with a single metric."""
        # Set up mock figure and axes
        mock_fig = MagicMock()
        mock_ax = MagicMock()
        mock_subplots.return_value = (mock_fig, mock_ax)
        
        # Create options with a single metric
        options = CharacterArcOptions(
            width=800,
            height=600,
            metrics=['emotional_state'],
            show_chapter_markers=True
        )
        
        # Call render
        result = self.visualizer.render(options)
        
        # Verify result
        self.assertEqual(result, mock_fig)
        
        # Verify mocks were called correctly
        mock_subplots.assert_called_once()
        self.mock_data_provider.get_data.assert_called_once()
        
        # Verify that the figure was configured
        mock_fig.suptitle.assert_called_once_with(
            "Character Arcs", 
            fontsize=16, 
            fontweight='bold'
        )    
  
  @patch('matplotlib.pyplot.Figure.savefig')
    @patch('matplotlib.pyplot.subplots')
    def test_render_multi_metric(self, mock_subplots, mock_savefig):
        """Test rendering the visualization with multiple metrics."""
        # Set up mock figure and axes
        mock_fig = MagicMock()
        mock_ax = MagicMock()
        mock_subplots.return_value = (mock_fig, mock_ax)
        
        # Create options with multiple metrics
        options = CharacterArcOptions(
            width=800,
            height=600,
            metrics=['emotional_state', 'power', 'morality'],
            show_chapter_markers=True
        )
        
        # Call render
        result = self.visualizer.render(options)
        
        # Verify result
        self.assertEqual(result, mock_fig)
        
        # Verify mocks were called correctly
        mock_subplots.assert_called_once()
        self.mock_data_provider.get_data.assert_called_once()
        
        # Verify that the figure was configured
        mock_fig.suptitle.assert_called_once_with(
            "Character Arcs", 
            fontsize=16, 
            fontweight='bold'
        )
    
    @patch('matplotlib.pyplot.Figure.savefig')
    @patch('matplotlib.pyplot.subplots')
    @patch('matplotlib.pyplot.close')
    def test_save(self, mock_close, mock_subplots, mock_savefig):
        """Test saving the visualization."""
        # Set up mock figure and axes
        mock_fig = MagicMock()
        mock_ax = MagicMock()
        mock_subplots.return_value = (mock_fig, mock_ax)
        
        # Create options
        options = CharacterArcOptions(
            width=800,
            height=600,
            output_format='png',
            dpi=100
        )
        
        # Call save
        result = self.visualizer.save('test.png', options)
        
        # Verify result
        self.assertIsInstance(result, ImageVisualizationResult)
        self.assertEqual(result.file_path, 'test.png')
        self.assertEqual(result.format, 'png')
        self.assertEqual(result.visualization_type, 'character_arcs')
        self.assertEqual(result.width, 800)
        self.assertEqual(result.height, 600)
        self.assertEqual(result.dpi, 100)
        
        # Verify mocks were called correctly
        mock_savefig.assert_called_once_with('test.png', dpi=100, format='png')
        mock_close.assert_called_once_with(mock_fig)
    
    def test_draw_character_arcs(self):
        """Test drawing character arcs."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Create options
        options = CharacterArcOptions(
            show_chapter_markers=True
        )
        
        # Call draw_character_arcs
        self.visualizer._draw_character_arcs(
            mock_ax, 
            self.sample_data['characters'], 
            self.sample_data['chapters'], 
            self.sample_data['metrics'], 
            options
        )
        
        # Verify that plot was called for each character
        self.assertEqual(mock_ax.plot.call_count, len(self.sample_data['characters']))
        
        # Verify that grid was set
        mock_ax.grid.assert_called_once_with(True, linestyle='--', alpha=0.7)
    
    def test_draw_multi_metric_arcs(self):
        """Test drawing multi-metric character arcs."""
        # Create mock figure and axes
        mock_fig = MagicMock()
        mock_ax = MagicMock()
        mock_ax.figure = mock_fig
        
        # Create options
        options = CharacterArcOptions(
            show_chapter_markers=True
        )
        
        # Call draw_multi_metric_arcs
        self.visualizer._draw_multi_metric_arcs(
            mock_ax, 
            self.sample_data['characters'], 
            self.sample_data['chapters'], 
            self.sample_data['metrics'], 
            options
        )
        
        # Verify that figure was cleared
        mock_fig.clear.assert_called_once()
        
        # Verify that subplots were added
        self.assertGreaterEqual(mock_fig.add_subplot.call_count, len(self.sample_data['metrics']))
    
    def test_add_legend(self):
        """Test legend addition."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Create options
        options = CharacterArcOptions()
        
        # Call add_legend
        self.visualizer._add_legend(mock_ax, self.sample_data['characters'], options)
        
        # Verify that legend was added
        mock_ax.legend.assert_called_once()
    
    def test_get_genre_metrics(self):
        """Test getting genre-specific metrics."""
        # Test with known genres
        fantasy_metrics = self.visualizer.get_genre_metrics('fantasy')
        self.assertIn('power', fantasy_metrics)
        self.assertIn('magical_ability', fantasy_metrics)
        
        sci_fi_metrics = self.visualizer.get_genre_metrics('sci_fi')
        self.assertIn('technology_mastery', sci_fi_metrics)
        self.assertIn('adaptation', sci_fi_metrics)
        
        # Test with unknown genre
        unknown_metrics = self.visualizer.get_genre_metrics('unknown_genre')
        self.assertIn('emotional_state', unknown_metrics)
        self.assertIn('power', unknown_metrics)
    
    def test_render_with_no_characters(self):
        """Test rendering with no characters."""
        # Configure mock to return empty characters
        self.mock_data_provider.get_data.return_value = {
            'characters': [],
            'chapters': self.sample_data['chapters'],
            'metrics': self.sample_data['metrics'],
            'metadata': {'character_count': 0, 'chapter_count': 3}
        }
        
        # Create options
        options = CharacterArcOptions()
        
        # Call render and expect an error
        with self.assertRaises(VisualizationError):
            self.visualizer.render(options)
    
    def test_render_with_no_chapters(self):
        """Test rendering with no chapters."""
        # Configure mock to return empty chapters
        self.mock_data_provider.get_data.return_value = {
            'characters': self.sample_data['characters'],
            'chapters': [],
            'metrics': self.sample_data['metrics'],
            'metadata': {'character_count': 2, 'chapter_count': 0}
        }
        
        # Create options
        options = CharacterArcOptions()
        
        # Call render and expect an error
        with self.assertRaises(VisualizationError):
            self.visualizer.render(options)
    
    def test_render_with_data_error(self):
        """Test rendering with data error."""
        # Configure mock to return error
        self.mock_data_provider.get_data.return_value = {'error': 'Test error'}
        
        # Create options
        options = CharacterArcOptions()
        
        # Call render and expect an error
        with self.assertRaises(VisualizationError):
            self.visualizer.render(options)class T
estThemeAnalysisVisualizer(unittest.TestCase):
    """Test the ThemeAnalysisVisualizer class."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create a mock data provider
        self.mock_data_provider = MagicMock(spec=ThemeAnalysisDataProvider)
        self.mock_data_provider.novel_id = 123
        
        # Create sample data
        self.sample_data = {
            'themes': [
                {
                    'id': 1,
                    'name': 'Love',
                    'description': 'Theme of love and relationships',
                    'overall_strength': 0.8,
                    'chapter_presence': [
                        {'chapter_id': 1, 'chapter_number': 1, 'strength': 0.5},
                        {'chapter_id': 2, 'chapter_number': 2, 'strength': 0.7},
                        {'chapter_id': 3, 'chapter_number': 3, 'strength': 0.9}
                    ]
                },
                {
                    'id': 2,
                    'name': 'Conflict',
                    'description': 'Theme of conflict and struggle',
                    'overall_strength': 0.6,
                    'chapter_presence': [
                        {'chapter_id': 1, 'chapter_number': 1, 'strength': 0.8},
                        {'chapter_id': 2, 'chapter_number': 2, 'strength': 0.6},
                        {'chapter_id': 3, 'chapter_number': 3, 'strength': 0.4}
                    ]
                },
                {
                    'id': 3,
                    'name': 'Growth',
                    'description': 'Theme of personal growth',
                    'overall_strength': 0.7,
                    'chapter_presence': [
                        {'chapter_id': 1, 'chapter_number': 1, 'strength': 0.3},
                        {'chapter_id': 2, 'chapter_number': 2, 'strength': 0.6},
                        {'chapter_id': 3, 'chapter_number': 3, 'strength': 0.9}
                    ]
                }
            ],
            'chapters': [
                {'id': 1, 'number': 1, 'title': 'Chapter 1'},
                {'id': 2, 'number': 2, 'title': 'Chapter 2'},
                {'id': 3, 'number': 3, 'title': 'Chapter 3'}
            ],
            'metadata': {
                'theme_count': 3,
                'chapter_count': 3,
                'retrieved_at': '2023-01-01T12:00:00'
            }
        }
        
        # Configure the mock data provider
        self.mock_data_provider.get_data.return_value = self.sample_data
        
        # Create the visualizer
        self.visualizer = ThemeAnalysisVisualizer(self.mock_data_provider)
    
    @patch('matplotlib.pyplot.Figure.savefig')
    @patch('matplotlib.pyplot.subplots')
    def test_render_radar_chart(self, mock_subplots, mock_savefig):
        """Test rendering the visualization with radar chart."""
        # Set up mock figure and axes
        mock_fig = MagicMock()
        mock_ax = MagicMock()
        mock_subplots.return_value = (mock_fig, mock_ax)
        
        # Create options for radar chart
        options = ThemeAnalysisOptions(
            width=800,
            height=600,
            visualization_type='radar',
            show_intensity=True
        )
        
        # Call render
        result = self.visualizer.render(options)
        
        # Verify result
        self.assertEqual(result, mock_fig)
        
        # Verify mocks were called correctly
        mock_subplots.assert_called_once()
        self.mock_data_provider.get_data.assert_called_once()
        
        # Verify that the figure was configured
        mock_fig.suptitle.assert_called_once_with(
            "Theme Analysis", 
            fontsize=16, 
            fontweight='bold'
        )    
   
 @patch('matplotlib.pyplot.Figure.savefig')
    @patch('matplotlib.pyplot.subplots')
    def test_render_heatmap(self, mock_subplots, mock_savefig):
        """Test rendering the visualization with heatmap."""
        # Set up mock figure and axes
        mock_fig = MagicMock()
        mock_ax = MagicMock()
        mock_subplots.return_value = (mock_fig, mock_ax)
        
        # Create options for heatmap
        options = ThemeAnalysisOptions(
            width=800,
            height=600,
            visualization_type='heatmap',
            show_intensity=True
        )
        
        # Call render
        result = self.visualizer.render(options)
        
        # Verify result
        self.assertEqual(result, mock_fig)
        
        # Verify mocks were called correctly
        mock_subplots.assert_called_once()
        self.mock_data_provider.get_data.assert_called_once()
    
    @patch('matplotlib.pyplot.Figure.savefig')
    @patch('matplotlib.pyplot.subplots')
    def test_render_bar_chart(self, mock_subplots, mock_savefig):
        """Test rendering the visualization with bar chart."""
        # Set up mock figure and axes
        mock_fig = MagicMock()
        mock_ax = MagicMock()
        mock_subplots.return_value = (mock_fig, mock_ax)
        
        # Create options for bar chart
        options = ThemeAnalysisOptions(
            width=800,
            height=600,
            visualization_type='bar',
            show_intensity=True
        )
        
        # Call render
        result = self.visualizer.render(options)
        
        # Verify result
        self.assertEqual(result, mock_fig)
        
        # Verify mocks were called correctly
        mock_subplots.assert_called_once()
        self.mock_data_provider.get_data.assert_called_once()
    
    @patch('matplotlib.pyplot.Figure.savefig')
    @patch('matplotlib.pyplot.subplots')
    @patch('matplotlib.pyplot.close')
    def test_save(self, mock_close, mock_subplots, mock_savefig):
        """Test saving the visualization."""
        # Set up mock figure and axes
        mock_fig = MagicMock()
        mock_ax = MagicMock()
        mock_subplots.return_value = (mock_fig, mock_ax)
        
        # Create options
        options = ThemeAnalysisOptions(
            width=800,
            height=600,
            output_format='png',
            dpi=100
        )
        
        # Call save
        result = self.visualizer.save('test.png', options)
        
        # Verify result
        self.assertIsInstance(result, ImageVisualizationResult)
        self.assertEqual(result.file_path, 'test.png')
        self.assertEqual(result.format, 'png')
        self.assertEqual(result.visualization_type, 'theme_analysis')
        self.assertEqual(result.width, 800)
        self.assertEqual(result.height, 600)
        self.assertEqual(result.dpi, 100)
        
        # Verify mocks were called correctly
        mock_savefig.assert_called_once_with('test.png', dpi=100, format='png')
        mock_close.assert_called_once_with(mock_fig)    
    
@patch('matplotlib.pyplot.subplot')
    def test_draw_radar_chart(self, mock_subplot):
        """Test drawing radar chart."""
        # Create mock axes
        mock_ax = MagicMock()
        mock_subplot.return_value = mock_ax
        
        # Create options
        options = ThemeAnalysisOptions(
            show_intensity=True
        )
        
        # Call draw_radar_chart
        self.visualizer._draw_radar_chart(
            mock_ax, 
            self.sample_data['themes'], 
            self.sample_data['chapters'], 
            options
        )
        
        # Verify that plot was called
        mock_ax.plot.assert_called()
        mock_ax.fill.assert_called()
    
    def test_draw_heatmap(self):
        """Test drawing heatmap."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Create options
        options = ThemeAnalysisOptions(
            show_intensity=True
        )
        
        # Call draw_heatmap
        self.visualizer._draw_heatmap(
            mock_ax, 
            self.sample_data['themes'], 
            self.sample_data['chapters'], 
            options
        )
        
        # Verify that imshow was called
        mock_ax.imshow.assert_called_once()
    
    def test_draw_bar_chart(self):
        """Test drawing bar chart."""
        # Create mock axes
        mock_ax = MagicMock()
        
        # Create options
        options = ThemeAnalysisOptions(
            show_intensity=True
        )
        
        # Call draw_bar_chart
        self.visualizer._draw_bar_chart(
            mock_ax, 
            self.sample_data['themes'], 
            self.sample_data['chapters'], 
            options
        )
        
        # Verify that bar was called
        mock_ax.bar.assert_called_once()
    
    @patch('json.load')
    @patch('os.path.exists')
    @patch('builtins.open', new_callable=MagicMock)
    def test_get_custom_themes(self, mock_open, mock_exists, mock_json_load):
        """Test getting custom themes."""
        # Mock os.path.exists to return True
        mock_exists.return_value = True
        
        # Mock json.load to return a list of themes
        mock_themes = [
            {
                'name': 'Custom Theme',
                'description': 'A custom theme',
                'keywords': ['keyword1', 'keyword2'],
                'importance': 7
            }
        ]
        mock_json_load.return_value = mock_themes
        
        # Call get_custom_themes
        themes = self.visualizer.get_custom_themes()
        
        # Verify result
        self.assertEqual(themes, mock_themes)
        
        # Verify mocks were called correctly
        mock_exists.assert_called_once()
        mock_open.assert_called_once()
        mock_json_load.assert_called_once()
    
    @patch('json.dump')
    @patch('os.makedirs')
    @patch('builtins.open', new_callable=MagicMock)
    def test_add_custom_theme(self, mock_open, mock_makedirs, mock_json_dump):
        """Test adding a custom theme."""
        # Mock _get_custom_themes to return an empty list
        self.visualizer._get_custom_themes = MagicMock(return_value=[])
        
        # Call add_custom_theme
        result = self.visualizer.add_custom_theme(
            'Custom Theme',
            'A custom theme',
            ['keyword1', 'keyword2'],
            7.0
        )
        
        # Verify result
        self.assertTrue(result)
        
        # Verify mocks were called correctly
        self.visualizer._get_custom_themes.assert_called_once()
        mock_makedirs.assert_called_once()
        mock_open.assert_called_once()
        mock_json_dump.assert_called_once()
    
    def test_detect_themes(self):
        """Test theme detection."""
        # Mock _get_custom_themes to return a list of themes
        mock_themes = [
            {
                'name': 'Love',
                'description': 'Theme of love',
                'keywords': ['love', 'heart', 'romance'],
                'importance': 8
            },
            {
                'name': 'Conflict',
                'description': 'Theme of conflict',
                'keywords': ['fight', 'battle', 'war'],
                'importance': 7
            }
        ]
        self.visualizer._get_custom_themes = MagicMock(return_value=mock_themes)
        
        # Call detect_themes with a text containing keywords
        text = "This is a story about love and romance. The heart of the story is about relationships."
        detected_themes = self.visualizer.detect_themes(text)
        
        # Verify result
        self.assertGreater(len(detected_themes), 0)
        self.assertEqual(detected_themes[0]['name'], 'Love')
    
    def test_render_with_no_themes(self):
        """Test rendering with no themes."""
        # Configure mock to return empty themes
        self.mock_data_provider.get_data.return_value = {
            'themes': [],
            'chapters': self.sample_data['chapters'],
            'metadata': {'theme_count': 0, 'chapter_count': 3}
        }
        
        # Create options
        options = ThemeAnalysisOptions()
        
        # Call render and expect an error
        with self.assertRaises(VisualizationError):
            self.visualizer.render(options)
    
    def test_render_with_no_chapters(self):
        """Test rendering with no chapters."""
        # Configure mock to return empty chapters
        self.mock_data_provider.get_data.return_value = {
            'themes': self.sample_data['themes'],
            'chapters': [],
            'metadata': {'theme_count': 3, 'chapter_count': 0}
        }
        
        # Create options
        options = ThemeAnalysisOptions()
        
        # Call render and expect an error
        with self.assertRaises(VisualizationError):
            self.visualizer.render(options)
    
    def test_render_with_data_error(self):
        """Test rendering with data error."""
        # Configure mock to return error
        self.mock_data_provider.get_data.return_value = {'error': 'Test error'}
        
        # Create options
        options = ThemeAnalysisOptions()
        
        # Call render and expect an error
        with self.assertRaises(VisualizationError):
            self.visualizer.render(options)