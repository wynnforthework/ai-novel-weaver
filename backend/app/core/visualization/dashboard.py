"""
Dashboard generator for novel visualizations.
"""

import os
import logging
import json
import shutil
from typing import Dict, Any, Optional, List, Union
from datetime import datetime
import matplotlib.pyplot as plt
from jinja2 import Environment, FileSystemLoader, select_autoescape

from .base import BaseVisualizer, VisualizationError
from .options import DashboardOptions
from .results import HtmlVisualizationResult, ImageVisualizationResult, DashboardVisualizationResult
from .novel_visualizer import NovelVisualizer

logger = logging.getLogger(__name__)

class DashboardGenerator:
    """Generator for visualization dashboards."""
    
    def __init__(self, novel_id: int, output_dir: Optional[str] = None):
        """
        Initialize the dashboard generator.
        
        Args:
            novel_id: ID of the novel
            output_dir: Directory to save visualizations (optional)
        """
        self.novel_id = novel_id
        
        # Set output directory
        if output_dir:
            self.output_dir = output_dir
        else:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            self.output_dir = os.path.join(os.getcwd(), 'visualizations', f'novel_{novel_id}', f'dashboard_{timestamp}')
        
        # Create output directory if it doesn't exist
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Create components directory
        self.components_dir = os.path.join(self.output_dir, 'components')
        os.makedirs(self.components_dir, exist_ok=True)
        
        # Create cache directory
        self.cache_dir = os.path.join(self.output_dir, 'cache')
        os.makedirs(self.cache_dir, exist_ok=True)
        
        # Initialize the novel visualizer
        self.visualizer = NovelVisualizer(novel_id, config={'output_base_dir': self.components_dir})
        
        # Initialize Jinja2 environment for templates
        self.template_dir = os.path.join(os.path.dirname(__file__), 'templates')
        os.makedirs(self.template_dir, exist_ok=True)
        
        self.jinja_env = Environment(
            loader=FileSystemLoader(self.template_dir),
            autoescape=select_autoescape(['html', 'xml'])
        )
    
    def generate_dashboard(self, options: Optional[DashboardOptions] = None) -> DashboardVisualizationResult:
        """
        Generate a comprehensive visualization dashboard.
        
        Args:
            options: Options for the dashboard
            
        Returns:
            A DashboardVisualizationResult object
        """
        # Get options
        if options is None:
            options = DashboardOptions()
        
        # Create output directory
        output_dir = self._create_output_directory()
        
        # Generate visualizations
        component_results = self._generate_visualizations(options, output_dir)
        
        # Generate dashboard HTML
        dashboard_path = self._generate_dashboard_html(component_results, options, output_dir)
        
        # Create dashboard result
        result = DashboardVisualizationResult(
            file_path=dashboard_path,
            metadata={
                'novel_id': self.novel_id,
                'component_count': len(component_results),
                'created_at': datetime.now().isoformat(),
                'options': options.to_dict()
            },
            title="Novel Visualization Dashboard",
            description="Comprehensive dashboard of novel visualizations",
            dependencies=[],  # Will be filled by update_html_with_components
            is_interactive=options.interactive,
            component_results=component_results
        )
        
        # Update HTML with components
        result.update_html_with_components()
        
        return result
    
    def _create_output_directory(self) -> str:
        """
        Create the output directory for the dashboard.
        
        Returns:
            The path to the output directory
        """
        # Create a directory structure like visualizations/novel_{id}/dashboard_{timestamp}
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_dir = os.path.join(self.output_dir, f'dashboard_{timestamp}')
        
        os.makedirs(output_dir, exist_ok=True)
        logger.debug(f"Created output directory: {output_dir}")
        
        return output_dir
    
    def _generate_visualizations(self, options: DashboardOptions, output_dir: str) -> List[Union[ImageVisualizationResult, HtmlVisualizationResult]]:
        """
        Generate visualizations for the dashboard.
        
        Args:
            options: Options for the dashboard
            output_dir: Output directory for visualizations
            
        Returns:
            A list of visualization results
        """
        results = []
        
        # Generate visualizations based on options
        for viz_type in options.visualizations:
            try:
                # Check if we can use a cached visualization
                cached_path = self.use_cached_visualization(viz_type, 3600)  # Use cache if less than 1 hour old
                
                if cached_path and os.path.exists(cached_path):
                    # Copy the cached visualization to the output directory
                    new_path = os.path.join(output_dir, os.path.basename(cached_path))
                    shutil.copy2(cached_path, new_path)
                    
                    # Create a result based on the file type
                    if cached_path.lower().endswith(('.png', '.jpg', '.jpeg', '.svg')):
                        result = ImageVisualizationResult(
                            file_path=new_path,
                            format=os.path.splitext(cached_path)[1][1:],
                            visualization_type=viz_type,
                            metadata={'novel_id': self.novel_id, 'cached': True},
                            title=f"{viz_type.replace('_', ' ').title()}",
                            description=f"Visualization of {viz_type.replace('_', ' ')}"
                        )
                    else:
                        result = HtmlVisualizationResult(
                            file_path=new_path,
                            visualization_type=viz_type,
                            metadata={'novel_id': self.novel_id, 'cached': True},
                            title=f"{viz_type.replace('_', ' ').title()}",
                            description=f"Visualization of {viz_type.replace('_', ' ')}"
                        )
                    
                    results.append(result)
                    continue
                
                # Generate visualization
                if viz_type == 'novel_structure':
                    result = self.visualizer.visualize_novel_structure()
                elif viz_type == 'character_relationships':
                    result = self.visualizer.visualize_character_relationships()
                elif viz_type == 'timeline':
                    result = self.visualizer.visualize_timeline()
                elif viz_type == 'world_map':
                    result = self.visualizer.visualize_world_map()
                elif viz_type == 'character_arcs':
                    result = self.visualizer.visualize_character_arcs()
                elif viz_type == 'theme_analysis':
                    result = self.visualizer.visualize_theme_analysis()
                else:
                    logger.warning(f"Unknown visualization type: {viz_type}")
                    continue
                
                # Copy the result to the dashboard directory
                new_path = os.path.join(output_dir, os.path.basename(result.file_path))
                if os.path.exists(result.file_path):
                    shutil.copy2(result.file_path, new_path)
                    # Update the file path
                    result.file_path = new_path
                    results.append(result)
                else:
                    logger.warning(f"Visualization file does not exist: {result.file_path}")
            except Exception as e:
                logger.error(f"Error generating visualization {viz_type}: {e}")
        
        return results
    
    def _generate_dashboard_html(self, component_results: List[Union[ImageVisualizationResult, HtmlVisualizationResult]], 
                               options: DashboardOptions, output_dir: str) -> str:
        """
        Generate the dashboard HTML.
        
        Args:
            component_results: List of visualization results
            options: Options for the dashboard
            output_dir: Output directory for the dashboard
            
        Returns:
            The path to the generated HTML file
        """
        # Get dashboard template
        template = self._get_dashboard_template(options.layout)
        
        # Replace placeholders with visualization references
        for result in component_results:
            placeholder = f"{{{{visualization:{result.visualization_type}}}}}"
            rel_path = os.path.basename(result.file_path)
            
            if result.format in ['png', 'jpg', 'jpeg', 'svg']:
                # Image visualization
                replacement = f'<div class="visualization-container">\n'
                replacement += f'  <h3>{result.title}</h3>\n'
                replacement += f'  <img src="{rel_path}" alt="{result.title}" class="visualization-image">\n'
                if result.description:
                    replacement += f'  <p class="visualization-description">{result.description}</p>\n'
                replacement += f'</div>'
            elif result.format == 'html':
                # HTML visualization (iframe)
                replacement = f'<div class="visualization-container">\n'
                replacement += f'  <h3>{result.title}</h3>\n'
                replacement += f'  <iframe src="{rel_path}" title="{result.title}" class="visualization-frame"></iframe>\n'
                if result.description:
                    replacement += f'  <p class="visualization-description">{result.description}</p>\n'
                replacement += f'</div>'
            else:
                # Unknown format, use a link
                replacement = f'<div class="visualization-container">\n'
                replacement += f'  <h3>{result.title}</h3>\n'
                replacement += f'  <a href="{rel_path}" target="_blank" class="visualization-link">View {result.title}</a>\n'
                if result.description:
                    replacement += f'  <p class="visualization-description">{result.description}</p>\n'
                replacement += f'</div>'
            
            template = template.replace(placeholder, replacement)
        
        # Add metadata
        template = template.replace('{{dashboard_title}}', 'Novel Visualization Dashboard')
        template = template.replace('{{novel_id}}', str(self.novel_id))
        template = template.replace('{{generated_date}}', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        # Write the HTML file
        dashboard_path = os.path.join(output_dir, 'dashboard.html')
        with open(dashboard_path, 'w', encoding='utf-8') as f:
            f.write(template)
        
        return dashboard_path
    
    def generate_dashboard_lazy(self, options: Optional[DashboardOptions] = None) -> DashboardVisualizationResult:
        """
        Generate a visualization dashboard with lazy loading.
        
        Args:
            options: Options for the dashboard
            
        Returns:
            A DashboardVisualizationResult object
        """
        # Get options
        if options is None:
            options = DashboardOptions()
        
        # Create output directory
        output_dir = self._create_output_directory()
        
        # Generate dashboard HTML with placeholders
        dashboard_path = self._generate_lazy_dashboard_html(options, output_dir)
        
        # Create dashboard result
        result = DashboardVisualizationResult(
            file_path=dashboard_path,
            metadata={
                'novel_id': self.novel_id,
                'lazy_loading': True,
                'created_at': datetime.now().isoformat(),
                'options': options.to_dict()
            },
            title="Novel Visualization Dashboard (Lazy Loading)",
            description="Comprehensive dashboard of novel visualizations with lazy loading",
            dependencies=[],
            is_interactive=options.interactive,
            component_results=[]
        )
        
        return result
    
    def _generate_lazy_dashboard_html(self, options: DashboardOptions, output_dir: str) -> str:
        """
        Generate the dashboard HTML with lazy loading.
        
        Args:
            options: Options for the dashboard
            output_dir: Output directory for the dashboard
            
        Returns:
            The path to the generated HTML file
        """
        # Get dashboard template
        template = self._get_dashboard_template(options.layout)
        
        # Add lazy loading script
        lazy_script = """
        <script>
            // Lazy loading for visualizations
            document.addEventListener('DOMContentLoaded', function() {
                // Function to load a visualization
                function loadVisualization(type) {
                    const placeholder = document.getElementById('placeholder-' + type);
                    if (!placeholder) return;
                    
                    // Show loading indicator
                    placeholder.innerHTML = '<div class="loading">Loading visualization...</div>';
                    
                    // Make AJAX request to generate visualization
                    fetch('/api/visualizations/' + type + '?novel_id={{novel_id}}')
                        .then(response => response.json())
                        .then(data => {
                            if (data.success) {
                                // Replace placeholder with visualization
                                if (data.format === 'html') {
                                    placeholder.innerHTML = `<iframe src="${data.url}" class="visualization-frame"></iframe>`;
                                } else {
                                    placeholder.innerHTML = `<img src="${data.url}" class="visualization-image">`;
                                }
                            } else {
                                placeholder.innerHTML = '<div class="error">Failed to load visualization</div>';
                            }
                        })
                        .catch(error => {
                            console.error('Error loading visualization:', error);
                            placeholder.innerHTML = '<div class="error">Error loading visualization</div>';
                        });
                }
                
                // Add intersection observer for lazy loading
                const observer = new IntersectionObserver((entries, observer) => {
                    entries.forEach(entry => {
                        if (entry.isIntersecting) {
                            const type = entry.target.dataset.vizType;
                            loadVisualization(type);
                            observer.unobserve(entry.target);
                        }
                    });
                });
                
                // Observe all visualization placeholders
                document.querySelectorAll('.visualization-placeholder').forEach(placeholder => {
                    observer.observe(placeholder);
                });
            });
        </script>
        """
        
        # Add lazy loading styles
        lazy_styles = """
        <style>
            .visualization-placeholder {
                min-height: 300px;
                display: flex;
                align-items: center;
                justify-content: center;
                background-color: #f9f9f9;
                border: 1px dashed #ccc;
                border-radius: 5px;
            }
            .loading {
                padding: 20px;
                text-align: center;
                color: #666;
            }
            .error {
                padding: 20px;
                text-align: center;
                color: #d9534f;
            }
        </style>
        """
        
        # Add lazy loading script and styles to template
        template = template.replace('</head>', f'{lazy_styles}\n</head>')
        template = template.replace('</body>', f'{lazy_script}\n</body>')
        
        # Replace visualization placeholders with lazy loading placeholders
        for viz_type in options.visualizations:
            placeholder = f"{{{{visualization:{viz_type}}}}}"
            replacement = f'<div id="placeholder-{viz_type}" class="visualization-placeholder" data-viz-type="{viz_type}">'
            replacement += f'<button onclick="loadVisualization(\'{viz_type}\')" class="load-button">Load {viz_type.replace("_", " ").title()}</button>'
            replacement += f'</div>'
            template = template.replace(placeholder, replacement)
        
        # Add metadata
        template = template.replace('{{dashboard_title}}', 'Novel Visualization Dashboard (Lazy Loading)')
        template = template.replace('{{novel_id}}', str(self.novel_id))
        template = template.replace('{{generated_date}}', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        # Write the HTML file
        dashboard_path = os.path.join(output_dir, 'dashboard_lazy.html')
        with open(dashboard_path, 'w', encoding='utf-8') as f:
            f.write(template)
        
        return dashboard_path
    
    def get_cached_visualizations(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get cached visualizations for the novel.
        
        Returns:
            A dictionary of visualization types to lists of visualization metadata
        """
        # Get visualization history from the visualizer
        history = self.visualizer.get_visualization_history()
        
        # Group by visualization type
        result = {}
        for item in history:
            viz_type = item.get('visualization_type')
            if viz_type not in result:
                result[viz_type] = []
            result[viz_type].append(item)
        
        # Sort each list by creation time (newest first)
        for viz_type in result:
            result[viz_type].sort(key=lambda x: x.get('creation_time', ''), reverse=True)
        
        return result
    
    def use_cached_visualization(self, viz_type: str, max_age_seconds: int = 3600) -> Optional[str]:
        """
        Use a cached visualization if available and recent.
        
        Args:
            viz_type: The visualization type
            max_age_seconds: Maximum age in seconds for a visualization to be considered recent
            
        Returns:
            The path to the cached visualization, or None if no suitable cache is available
        """
        # Get cached visualizations
        cached = self.get_cached_visualizations()
        
        # Check if we have any cached visualizations of this type
        if viz_type not in cached or not cached[viz_type]:
            return None
        
        # Get the most recent visualization
        most_recent = cached[viz_type][0]
        
        # Check if it's recent enough
        if 'creation_time' in most_recent:
            creation_time = datetime.fromisoformat(most_recent['creation_time'])
            age_seconds = (datetime.now() - creation_time).total_seconds()
            if age_seconds <= max_age_seconds:
                return most_recent.get('file_path')
        
        return None
    
    def _get_dashboard_template(self, layout: str) -> str:
        """
        Get the dashboard template for the specified layout.
        
        Args:
            layout: The layout type (grid, tabs, flow)
            
        Returns:
            The template HTML
        """
        # Define template paths
        template_paths = {
            'grid': os.path.join(self.template_dir, 'dashboard_grid.html'),
            'tabs': os.path.join(self.template_dir, 'dashboard_tabs.html'),
            'flow': os.path.join(self.template_dir, 'dashboard_flow.html'),
        }
        
        # Get template path
        template_path = template_paths.get(layout, template_paths['grid'])
        
        # Check if template exists
        if not os.path.exists(template_path):
            # Create default template
            if layout == 'tabs':
                template = self._create_tabs_template()
            elif layout == 'flow':
                template = self._create_flow_template()
            else:  # grid
                template = self._create_grid_template()
            
            # Save template
            with open(template_path, 'w', encoding='utf-8') as f:
                f.write(template)
        else:
            # Read template
            with open(template_path, 'r', encoding='utf-8') as f:
                template = f.read()
        
        return template    
        
    def _create_grid_template(self) -> str:
        """
        Create a grid layout template.
        
        Returns:
            The template HTML
        """
        return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{dashboard_title}}</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .dashboard-header {
            background-color: #fff;
            padding: 20px;
            margin-bottom: 20px;
            border-radius: 5px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        .dashboard-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
            gap: 20px;
        }
        .visualization-container {
            background-color: #fff;
            padding: 20px;
            border-radius: 5px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        .visualization-image {
            max-width: 100%;
            height: auto;
            display: block;
            margin: 0 auto;
        }
        .visualization-frame {
            width: 100%;
            height: 500px;
            border: none;
        }
        .visualization-link {
            display: inline-block;
            padding: 10px 15px;
            background-color: #007bff;
            color: #fff;
            text-decoration: none;
            border-radius: 5px;
        }
        .visualization-description {
            margin-top: 10px;
            color: #666;
        }
        h1, h2, h3 {
            color: #333;
        }
        .dashboard-footer {
            margin-top: 20px;
            text-align: center;
            color: #666;
            font-size: 0.8em;
        }
    </style>
</head>
<body>
    <div class="dashboard-header">
        <h1>{{dashboard_title}}</h1>
        <p>Novel ID: {{novel_id}} | Generated: {{generated_date}}</p>
    </div>
    
    <div class="dashboard-grid">
        <!-- Novel Structure -->
        <div class="visualization-container">
            <h2>Novel Structure</h2>
            {{visualization:novel_structure}}
        </div>
        
        <!-- Character Relationships -->
        <div class="visualization-container">
            <h2>Character Relationships</h2>
            {{visualization:character_relationships}}
        </div>
        
        <!-- Timeline -->
        <div class="visualization-container">
            <h2>Story Timeline</h2>
            {{visualization:timeline}}
        </div>
        
        <!-- World Map -->
        <div class="visualization-container">
            <h2>World Map</h2>
            {{visualization:world_map}}
        </div>
        
        <!-- Character Arcs -->
        <div class="visualization-container">
            <h2>Character Arcs</h2>
            {{visualization:character_arcs}}
        </div>
        
        <!-- Theme Analysis -->
        <div class="visualization-container">
            <h2>Theme Analysis</h2>
            {{visualization:theme_analysis}}
        </div>
    </div>
    
    <div class="dashboard-footer">
        <p>Generated by Novel Visualization Tools</p>
    </div>
</body>
</html>
"""

    def _create_tabs_template(self) -> str:
        """
        Create a tabs layout template.
        
        Returns:
            The template HTML
        """
        return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{dashboard_title}}</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .dashboard-header {
            background-color: #fff;
            padding: 20px;
            margin-bottom: 20px;
            border-radius: 5px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        .tab {
            overflow: hidden;
            background-color: #fff;
            border-radius: 5px 5px 0 0;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        .tab button {
            background-color: inherit;
            float: left;
            border: none;
            outline: none;
            cursor: pointer;
            padding: 14px 16px;
            transition: 0.3s;
            font-size: 16px;
        }
        .tab button:hover {
            background-color: #ddd;
        }
        .tab button.active {
            background-color: #f1f1f1;
            border-bottom: 2px solid #007bff;
        }
        .tabcontent {
            display: none;
            padding: 20px;
            background-color: #fff;
            border-radius: 0 0 5px 5px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        .visualization-container {
            margin-bottom: 20px;
        }
        .visualization-image {
            max-width: 100%;
            height: auto;
            display: block;
            margin: 0 auto;
        }
        .visualization-frame {
            width: 100%;
            height: 600px;
            border: none;
        }
        .visualization-link {
            display: inline-block;
            padding: 10px 15px;
            background-color: #007bff;
            color: #fff;
            text-decoration: none;
            border-radius: 5px;
        }
        .visualization-description {
            margin-top: 10px;
            color: #666;
        }
        h1, h2, h3 {
            color: #333;
        }
        .dashboard-footer {
            margin-top: 20px;
            text-align: center;
            color: #666;
            font-size: 0.8em;
        }
    </style>
</head>
<body>
    <div class="dashboard-header">
        <h1>{{dashboard_title}}</h1>
        <p>Novel ID: {{novel_id}} | Generated: {{generated_date}}</p>
    </div>
    
    <div class="tab">
        <button class="tablinks" onclick="openTab(event, 'NovelStructure')" id="defaultOpen">Novel Structure</button>
        <button class="tablinks" onclick="openTab(event, 'CharacterRelationships')">Character Relationships</button>
        <button class="tablinks" onclick="openTab(event, 'Timeline')">Timeline</button>
        <button class="tablinks" onclick="openTab(event, 'WorldMap')">World Map</button>
        <button class="tablinks" onclick="openTab(event, 'CharacterArcs')">Character Arcs</button>
        <button class="tablinks" onclick="openTab(event, 'ThemeAnalysis')">Theme Analysis</button>
    </div>
    
    <div id="NovelStructure" class="tabcontent">
        <h2>Novel Structure</h2>
        {{visualization:novel_structure}}
    </div>
    
    <div id="CharacterRelationships" class="tabcontent">
        <h2>Character Relationships</h2>
        {{visualization:character_relationships}}
    </div>
    
    <div id="Timeline" class="tabcontent">
        <h2>Story Timeline</h2>
        {{visualization:timeline}}
    </div>
    
    <div id="WorldMap" class="tabcontent">
        <h2>World Map</h2>
        {{visualization:world_map}}
    </div>
    
    <div id="CharacterArcs" class="tabcontent">
        <h2>Character Arcs</h2>
        {{visualization:character_arcs}}
    </div>
    
    <div id="ThemeAnalysis" class="tabcontent">
        <h2>Theme Analysis</h2>
        {{visualization:theme_analysis}}
    </div>
    
    <div class="dashboard-footer">
        <p>Generated by Novel Visualization Tools</p>
    </div>
    
    <script>
        function openTab(evt, tabName) {
            var i, tabcontent, tablinks;
            tabcontent = document.getElementsByClassName("tabcontent");
            for (i = 0; i < tabcontent.length; i++) {
                tabcontent[i].style.display = "none";
            }
            tablinks = document.getElementsByClassName("tablinks");
            for (i = 0; i < tablinks.length; i++) {
                tablinks[i].className = tablinks[i].className.replace(" active", "");
            }
            document.getElementById(tabName).style.display = "block";
            evt.currentTarget.className += " active";
        }
        
        // Get the element with id="defaultOpen" and click on it
        document.getElementById("defaultOpen").click();
    </script>
</body>
</html>
"""

    def _create_flow_template(self) -> str:
        """
        Create a flow layout template.
        
        Returns:
            The template HTML
        """
        return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{dashboard_title}}</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .dashboard-header {
            background-color: #fff;
            padding: 20px;
            margin-bottom: 20px;
            border-radius: 5px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        .dashboard-flow {
            display: flex;
            flex-direction: column;
            gap: 20px;
        }
        .visualization-container {
            background-color: #fff;
            padding: 20px;
            border-radius: 5px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        .visualization-image {
            max-width: 100%;
            height: auto;
            display: block;
            margin: 0 auto;
        }
        .visualization-frame {
            width: 100%;
            height: 500px;
            border: none;
        }
        .visualization-link {
            display: inline-block;
            padding: 10px 15px;
            background-color: #007bff;
            color: #fff;
            text-decoration: none;
            border-radius: 5px;
        }
        .visualization-description {
            margin-top: 10px;
            color: #666;
        }
        h1, h2, h3 {
            color: #333;
        }
        .dashboard-footer {
            margin-top: 20px;
            text-align: center;
            color: #666;
            font-size: 0.8em;
        }
        .toc {
            background-color: #fff;
            padding: 20px;
            margin-bottom: 20px;
            border-radius: 5px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        .toc ul {
            list-style-type: none;
            padding: 0;
        }
        .toc li {
            margin-bottom: 10px;
        }
        .toc a {
            color: #007bff;
            text-decoration: none;
        }
        .toc a:hover {
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <div class="dashboard-header">
        <h1>{{dashboard_title}}</h1>
        <p>Novel ID: {{novel_id}} | Generated: {{generated_date}}</p>
    </div>
    
    <div class="toc">
        <h2>Table of Contents</h2>
        <ul>
            <li><a href="#novel-structure">Novel Structure</a></li>
            <li><a href="#character-relationships">Character Relationships</a></li>
            <li><a href="#timeline">Story Timeline</a></li>
            <li><a href="#world-map">World Map</a></li>
            <li><a href="#character-arcs">Character Arcs</a></li>
            <li><a href="#theme-analysis">Theme Analysis</a></li>
        </ul>
    </div>
    
    <div class="dashboard-flow">
        <!-- Novel Structure -->
        <div id="novel-structure" class="visualization-container">
            <h2>Novel Structure</h2>
            {{visualization:novel_structure}}
        </div>
        
        <!-- Character Relationships -->
        <div id="character-relationships" class="visualization-container">
            <h2>Character Relationships</h2>
            {{visualization:character_relationships}}
        </div>
        
        <!-- Timeline -->
        <div id="timeline" class="visualization-container">
            <h2>Story Timeline</h2>
            {{visualization:timeline}}
        </div>
        
        <!-- World Map -->
        <div id="world-map" class="visualization-container">
            <h2>World Map</h2>
            {{visualization:world_map}}
        </div>
        
        <!-- Character Arcs -->
        <div id="character-arcs" class="visualization-container">
            <h2>Character Arcs</h2>
            {{visualization:character_arcs}}
        </div>
        
        <!-- Theme Analysis -->
        <div id="theme-analysis" class="visualization-container">
            <h2>Theme Analysis</h2>
            {{visualization:theme_analysis}}
        </div>
    </div>
    
    <div class="dashboard-footer">
        <p>Generated by Novel Visualization Tools</p>
    </div>
</body>
</html>
"""