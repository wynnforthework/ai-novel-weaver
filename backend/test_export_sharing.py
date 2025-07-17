"""
Unit tests for the visualization export and sharing functionality.
"""

import os
import sys
import unittest
import json
import zipfile
from unittest.mock import MagicMock, patch, mock_open

# Add the parent directory to the path so we can import the app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.app.core.visualization.export import VisualizationExportService
from backend.app.core.visualization.sharing import VisualizationSharingService
from backend.app.core.visualization.results import (
    VisualizationResult,
    ImageVisualizationResult,
    HtmlVisualizationResult,
    DashboardVisualizationResult
)
from backend.app.core.visualization.base import VisualizationError


class TestVisualizationExportService(unittest.TestCase):
    """Test the VisualizationExportService class."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create a mock output directory
        self.output_dir = '/path/to/exports'
        
        # Create the export service
        self.export_service = VisualizationExportService(self.output_dir)
        
        # Create sample visualization results
        self.image_result = ImageVisualizationResult(
            file_path='/path/to/visualization.png',
            format='png',
            visualization_type='novel_structure',
            metadata={'novel_id': 123},
            title='Novel Structure',
            description='Visualization of novel structure',
            width=800,
            height=600,
            dpi=100
        )
        
        self.html_result = HtmlVisualizationResult(
            file_path='/path/to/visualization.html',
            visualization_type='dashboard',
            metadata={'novel_id': 123},
            title='Dashboard',
            description='Visualization dashboard',
            dependencies=[],
            is_interactive=True
        )
    
    @patch('os.makedirs')
    @patch('shutil.copy2')
    def test_initialization(self, mock_copy, mock_makedirs):
        """Test initialization."""
        export_service = VisualizationExportService(self.output_dir)
        self.assertEqual(export_service.output_dir, self.output_dir)
        mock_makedirs.assert_called_once_with(self.output_dir, exist_ok=True)
    
    @patch('os.makedirs')
    @patch('shutil.copy2')
    @patch('PIL.Image.open')
    def test_export_to_png(self, mock_image_open, mock_copy, mock_makedirs):
        """Test exporting to PNG."""
        # Configure mocks
        mock_image = MagicMock()
        mock_image_open.return_value.__enter__.return_value = mock_image
        
        # Test exporting an image result to PNG
        result = self.export_service.export_to_png(self.image_result, dpi=300)
        
        # Verify result
        self.assertTrue(result.endswith('.png'))
        
        # If the source is already PNG, it should just copy the file
        mock_copy.assert_called_once()
    
    @patch('os.makedirs')
    @patch('PIL.Image.open')
    def test_export_to_pdf(self, mock_image_open, mock_makedirs):
        """Test exporting to PDF."""
        # Configure mocks
        mock_image = MagicMock()
        mock_image_open.return_value.__enter__.return_value = mock_image
        
        # Test exporting an image result to PDF
        with patch('PIL.Image.Image.save') as mock_save:
            result = self.export_service.export_to_pdf(self.image_result)
            
            # Verify result
            self.assertTrue(result.endswith('.pdf'))
            mock_save.assert_called_once()
    
    @patch('os.makedirs')
    @patch('PIL.Image.open')
    def test_export_to_svg(self, mock_image_open, mock_makedirs):
        """Test exporting to SVG."""
        # Configure mocks
        mock_image = MagicMock()
        mock_image_open.return_value.__enter__.return_value = mock_image
        
        # Test exporting an image result to SVG
        with patch('PIL.Image.Image.save') as mock_save:
            result = self.export_service.export_to_svg(self.image_result)
            
            # Verify result
            self.assertTrue(result.endswith('.svg'))
            mock_save.assert_called_once()
    
    @patch('os.makedirs')
    @patch('PIL.Image.open')
    def test_batch_export(self, mock_image_open, mock_makedirs):
        """Test batch exporting."""
        # Configure mocks
        mock_image = MagicMock()
        mock_image_open.return_value.__enter__.return_value = mock_image
        
        # Test batch exporting
        with patch('PIL.Image.Image.save') as mock_save:
            results = self.export_service.batch_export(
                [self.image_result, self.image_result],
                ['png', 'pdf']
            )
            
            # Verify results
            self.assertIn('png', results)
            self.assertIn('pdf', results)
            self.assertEqual(len(results['png']), 2)
            self.assertEqual(len(results['pdf']), 2)
    
    @patch('os.makedirs')
    @patch('tempfile.TemporaryDirectory')
    @patch('PIL.Image.open')
    @patch('zipfile.ZipFile')
    def test_create_export_package(self, mock_zipfile, mock_image_open, mock_temp_dir, mock_makedirs):
        """Test creating an export package."""
        # Configure mocks
        mock_image = MagicMock()
        mock_image_open.return_value.__enter__.return_value = mock_image
        mock_temp_dir.return_value.__enter__.return_value = '/tmp/export'
        mock_zip = MagicMock()
        mock_zipfile.return_value.__enter__.return_value = mock_zip
        
        # Test creating an export package
        with patch('PIL.Image.Image.save') as mock_save:
            result = self.export_service.create_export_package(
                [self.image_result, self.image_result],
                ['png', 'pdf']
            )
            
            # Verify result
            self.assertTrue(result.endswith('.zip'))
            mock_zip.write.assert_called()
    
    @patch('os.makedirs')
    @patch('imgkit.from_file')
    def test_export_html_to_image(self, mock_imgkit, mock_makedirs):
        """Test exporting HTML to image."""
        # Test exporting HTML to PNG
        result = self.export_service._export_html_to_image(self.html_result, 'png', dpi=300)
        
        # Verify result
        self.assertTrue(result.endswith('.png'))
        mock_imgkit.assert_called_once()
    
    @patch('os.makedirs')
    @patch('pdfkit.from_file')
    def test_export_html_to_pdf(self, mock_pdfkit, mock_makedirs):
        """Test exporting HTML to PDF."""
        # Test exporting HTML to PDF
        result = self.export_service._export_html_to_pdf(self.html_result)
        
        # Verify result
        self.assertTrue(result.endswith('.pdf'))
        mock_pdfkit.assert_called_once()
    
    @patch('os.makedirs')
    @patch('selenium.webdriver.Chrome')
    def test_export_html_to_svg(self, mock_chrome, mock_makedirs):
        """Test exporting HTML to SVG."""
        # Configure mocks
        mock_driver = MagicMock()
        mock_chrome.return_value = mock_driver
        mock_driver.execute_script.return_value = '<svg>Test SVG</svg>'
        
        # Mock open for writing SVG file
        m = mock_open()
        with patch('builtins.open', m):
            # Test exporting HTML to SVG
            result = self.export_service._export_html_to_svg(self.html_result)
            
            # Verify result
            self.assertTrue(result.endswith('.svg'))
            mock_driver.execute_script.assert_called_once()
            m().write.assert_called_once_with('<svg>Test SVG</svg>')


class TestVisualizationSharingService(unittest.TestCase):
    """Test the VisualizationSharingService class."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create a mock output directory
        self.output_dir = '/path/to/shared'
        self.share_base_url = 'http://example.com/shared'
        
        # Create the sharing service
        self.sharing_service = VisualizationSharingService(self.output_dir, self.share_base_url)
        
        # Create sample visualization results
        self.image_result = ImageVisualizationResult(
            file_path='/path/to/visualization.png',
            format='png',
            visualization_type='novel_structure',
            metadata={'novel_id': 123},
            title='Novel Structure',
            description='Visualization of novel structure',
            width=800,
            height=600,
            dpi=100
        )
        
        self.dashboard_result = DashboardVisualizationResult(
            file_path='/path/to/dashboard.html',
            metadata={'novel_id': 123},
            title='Dashboard',
            description='Visualization dashboard',
            dependencies=[],
            is_interactive=True,
            component_results=[self.image_result]
        )
    
    @patch('os.makedirs')
    def test_initialization(self, mock_makedirs):
        """Test initialization."""
        sharing_service = VisualizationSharingService(self.output_dir, self.share_base_url)
        self.assertEqual(sharing_service.output_dir, self.output_dir)
        self.assertEqual(sharing_service.share_base_url, self.share_base_url)
        mock_makedirs.assert_called_once_with(self.output_dir, exist_ok=True)
    
    @patch('os.makedirs')
    @patch('shutil.copy2')
    @patch('uuid.uuid4')
    def test_generate_share_link(self, mock_uuid, mock_copy, mock_makedirs):
        """Test generating a share link."""
        # Configure mocks
        mock_uuid.return_value = 'test-uuid'
        
        # Mock open for writing metadata file
        m = mock_open()
        with patch('builtins.open', m):
            # Test generating a share link
            result = self.sharing_service.generate_share_link(self.image_result)
            
            # Verify result
            self.assertEqual(result, f"{self.share_base_url}/test-uuid")
            mock_copy.assert_called_once()
            m().write.assert_called_once()
    
    @patch('os.makedirs')
    @patch('uuid.uuid4')
    @patch('backend.app.core.visualization.export.VisualizationExportService')
    @patch('zipfile.ZipFile')
    def test_create_export_package(self, mock_zipfile, mock_export_service, mock_uuid, mock_makedirs):
        """Test creating an export package."""
        # Configure mocks
        mock_uuid.return_value = 'test-uuid'
        mock_export = MagicMock()
        mock_export_service.return_value = mock_export
        mock_export.export_to_png.return_value = '/path/to/exported.png'
        mock_export.export_to_pdf.return_value = '/path/to/exported.pdf'
        mock_zip = MagicMock()
        mock_zipfile.return_value.__enter__.return_value = mock_zip
        
        # Mock open for writing metadata file
        m = mock_open()
        with patch('builtins.open', m):
            # Test creating an export package
            result = self.sharing_service.create_export_package(
                [self.image_result],
                ['png', 'pdf']
            )
            
            # Verify result
            self.assertTrue(result.endswith('.zip'))
            mock_export.export_to_png.assert_called_once()
            mock_export.export_to_pdf.assert_called_once()
            mock_zip.write.assert_called()
    
    @patch('os.makedirs')
    @patch('shutil.copy2')
    @patch('uuid.uuid4')
    @patch('zipfile.ZipFile')
    def test_export_dashboard(self, mock_zipfile, mock_uuid, mock_copy, mock_makedirs):
        """Test exporting a dashboard."""
        # Configure mocks
        mock_uuid.return_value = 'test-uuid'
        mock_zip = MagicMock()
        mock_zipfile.return_value.__enter__.return_value = mock_zip
        
        # Mock open for writing metadata file
        m = mock_open()
        with patch('builtins.open', m):
            # Test exporting a dashboard
            result = self.sharing_service.export_dashboard(self.dashboard_result, include_components=True)
            
            # Verify result
            self.assertTrue(result.endswith('.zip'))
            mock_copy.assert_called()
            mock_zip.write.assert_called()


if __name__ == '__main__':
    unittest.main()