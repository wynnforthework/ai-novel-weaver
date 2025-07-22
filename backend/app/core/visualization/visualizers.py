"""
Visualizers for different visualization types.
"""

import os
import logging
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import networkx as nx
import numpy as np
from typing import Dict, Any, Optional, List, Union, Tuple
from datetime import datetime
import matplotlib.font_manager as fm

# Configure matplotlib to support Chinese fonts
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans', 'Arial Unicode MS', 'Microsoft YaHei', 'WenQuanYi Micro Hei']
plt.rcParams['axes.unicode_minus'] = False  # Fix minus sign display issue

from .base import BaseVisualizer, VisualizationOptions, VisualizationError
from .options import NovelStructureOptions, CharacterRelationshipOptions, TimelineOptions, WorldMapOptions, CharacterArcOptions, ThemeAnalysisOptions
from .data_providers import NovelStructureDataProvider, CharacterRelationshipDataProvider, TimelineDataProvider, WorldMapDataProvider, CharacterArcDataProvider, ThemeAnalysisDataProvider
from .results import ImageVisualizationResult

# Import models directly from the models directory to avoid duplicate definitions
from ...models.novel import Novel, Volume, Arc, Chapter, NovelConfig

logger = logging.getLogger(__name__)

class NovelStructureVisualizer(BaseVisualizer):
    """Visualizer for novel structure."""
    
    def __init__(self, data_provider: NovelStructureDataProvider):
        """Initialize the visualizer."""
        super().__init__(data_provider)
    
    def render(self, options: Optional[NovelStructureOptions] = None) -> plt.Figure:
        """
        Render the novel structure visualization.
        
        Args:
            options: Options for the visualization
            
        Returns:
            A matplotlib Figure object
        """
        # Get options
        if options is None:
            options = NovelStructureOptions()
        
        # Get data
        data = self.data_provider.get_data()
        if 'error' in data:
            raise VisualizationError(f"Failed to get novel structure data: {data['error']}")
        
        # Extract data
        novel = data['novel']
        arcs = data['arcs']
        chapters = data['chapters']
        
        # Create figure
        fig, ax = plt.subplots(figsize=(options.width / 100, options.height / 100), dpi=options.dpi)
        
        # Set title
        fig.suptitle(f"Novel Structure: {novel['title']}", fontsize=16, fontweight='bold')
        
        # Calculate layout
        self._calculate_layout(ax, arcs, chapters, options)
        
        # Draw novel structure
        self._draw_structure(ax, novel, arcs, chapters, options)
        
        # Set axis properties
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
        
        # Add legend
        self._add_legend(ax, options)
        
        # Adjust layout
        plt.tight_layout()
        
        return fig
    
    def save(self, path: str, options: Optional[NovelStructureOptions] = None) -> ImageVisualizationResult:
        """
        Save the novel structure visualization to a file.
        
        Args:
            path: Path to save the visualization
            options: Options for the visualization
            
        Returns:
            An ImageVisualizationResult object
        """
        # Get options
        if options is None:
            options = NovelStructureOptions()
        
        # Ensure directory exists
        self._ensure_directory_exists(path)
        
        # Render the visualization
        fig = self.render(options)
        
        # Save the figure
        try:
            fig.savefig(path, dpi=options.dpi, format=options.output_format)
            plt.close(fig)
            
            # Get novel data for metadata
            data = self.data_provider.get_data()
            novel = data.get('novel', {})
            
            # Create result
            result = ImageVisualizationResult(
                file_path=path,
                format=options.output_format,
                visualization_type='novel_structure',
                metadata={
                    'novel_id': self.data_provider.novel_id,
                    'novel_title': novel.get('title', ''),
                    'arc_count': len(data.get('arcs', [])),
                    'chapter_count': len(data.get('chapters', [])),
                    'options': options.to_dict()
                },
                title=f"Novel Structure: {novel.get('title', '')}",
                description=f"Visualization of the structure of '{novel.get('title', '')}'",
                width=options.width,
                height=options.height,
                dpi=options.dpi
            )
            
            return result
        except Exception as e:
            raise VisualizationError(f"Failed to save novel structure visualization: {e}")
    
    def _calculate_layout(self, ax, arcs, chapters, options):
        """
        Calculate the layout for the visualization.
        
        Args:
            ax: The matplotlib Axes object
            arcs: The arcs data
            chapters: The chapters data
            options: The visualization options
        """
        # Calculate aspect ratio
        aspect_ratio = options.width / options.height
        
        # Calculate vertical spacing based on number of arcs
        num_arcs = len(arcs)
        
        # Adjust layout based on aspect ratio and number of arcs
        if aspect_ratio > 1.5:  # Landscape orientation
            self.title_y = 0.95
            
            # Calculate arc height and spacing based on number of arcs
            if num_arcs <= 3:
                self.arc_height = 0.15
                self.arc_spacing = 0.05
            elif num_arcs <= 6:
                self.arc_height = 0.12
                self.arc_spacing = 0.03
            else:
                self.arc_height = 0.08
                self.arc_spacing = 0.02
                
            # Calculate start position to center arcs vertically
            total_height = num_arcs * self.arc_height + (num_arcs - 1) * self.arc_spacing
            self.arc_start_y = 0.9 - ((1.0 - total_height) / 2)
            
            # Calculate horizontal spacing
            self.margin_x = 0.05
            self.content_width = 1.0 - (2 * self.margin_x)
            
        else:  # Portrait or square orientation
            self.title_y = 0.97
            
            # Calculate arc height and spacing based on number of arcs
            if num_arcs <= 3:
                self.arc_height = 0.12
                self.arc_spacing = 0.04
            elif num_arcs <= 6:
                self.arc_height = 0.09
                self.arc_spacing = 0.03
            else:
                self.arc_height = 0.06
                self.arc_spacing = 0.02
                
            # Calculate start position to center arcs vertically
            total_height = num_arcs * self.arc_height + (num_arcs - 1) * self.arc_spacing
            self.arc_start_y = 0.9 - ((1.0 - total_height) / 2)
            
            # Calculate horizontal spacing
            self.margin_x = 0.1
            self.content_width = 1.0 - (2 * self.margin_x)
        
        # Adjust for very small visualizations
        if options.width < 400 or options.height < 400:
            # Use smaller fonts and more compact layout
            self.small_visualization = True
        else:
            self.small_visualization = False
    
    def _draw_structure(self, ax, novel, arcs, chapters, options):
        """
        Draw the novel structure.
        
        Args:
            ax: The matplotlib Axes object
            novel: The novel data
            arcs: The arcs data
            chapters: The chapters data
            options: The visualization options
        """
        # Determine font sizes based on visualization size
        if hasattr(self, 'small_visualization') and self.small_visualization:
            title_fontsize = 10
            arc_title_fontsize = 8
        else:
            title_fontsize = 14
            arc_title_fontsize = 12
        
        # Draw novel title
        ax.text(0.5, self.title_y, novel['title'], 
                ha='center', va='center', fontsize=title_fontsize, fontweight='bold')
        
        # Draw arcs
        for i, arc in enumerate(arcs):
            # Calculate arc position
            arc_y = self.arc_start_y - (i * (self.arc_height + self.arc_spacing))
            
            # Draw arc box
            arc_rect = patches.Rectangle(
                (self.margin_x, arc_y - self.arc_height/2),
                self.content_width, self.arc_height,
                linewidth=1, edgecolor='blue', facecolor='lightblue', alpha=0.5
            )
            ax.add_patch(arc_rect)
            
            # Draw arc title
            title_text = arc['title']
            # Truncate long titles if needed
            if len(title_text) > 30 and hasattr(self, 'small_visualization') and self.small_visualization:
                title_text = title_text[:27] + "..."
                
            ax.text(0.5, arc_y, title_text, 
                    ha='center', va='center', fontsize=arc_title_fontsize, fontweight='bold')
            
            # Draw chapters for this arc
            arc_chapters = arc['chapters']
            if arc_chapters and options.expand_chapters:
                # Adjust spacing for chapters based on visualization size
                spacing = 0.02
                if hasattr(self, 'small_visualization') and self.small_visualization:
                    spacing = 0.01
                    
                self._draw_chapters(ax, arc_chapters, arc_y - self.arc_height/2 - spacing, options)
    
    def _draw_chapters(self, ax, chapters, y_pos, options):
        """
        Draw chapters for an arc.
        
        Args:
            ax: The matplotlib Axes object
            chapters: The chapters data
            y_pos: The y position to start drawing chapters
            options: The visualization options
        """
        # Determine if this is a small visualization
        is_small = hasattr(self, 'small_visualization') and self.small_visualization
        
        # Calculate chapter dimensions based on number of chapters and visualization size
        num_chapters = len(chapters)
        
        if is_small:
            # Smaller dimensions for small visualizations
            if num_chapters <= 5:
                chapter_height = 0.04
                chapter_spacing = 0.008
            elif num_chapters <= 10:
                chapter_height = 0.035
                chapter_spacing = 0.006
            else:
                chapter_height = 0.03
                chapter_spacing = 0.004
                
            # Font sizes for small visualizations
            chapter_number_fontsize = 6
            word_count_fontsize = 5
        else:
            # Normal dimensions
            if num_chapters <= 5:
                chapter_height = 0.05
                chapter_spacing = 0.01
            elif num_chapters <= 10:
                chapter_height = 0.04
                chapter_spacing = 0.008
            else:
                chapter_height = 0.035
                chapter_spacing = 0.005
                
            # Font sizes for normal visualizations
            chapter_number_fontsize = 8
            word_count_fontsize = 6
        
        # Calculate chapter width
        chapter_width = (self.content_width - ((num_chapters - 1) * chapter_spacing)) / num_chapters
        
        # For very narrow chapters, use a grid layout instead of a row
        if chapter_width < 0.03:
            return self._draw_chapters_grid(ax, chapters, y_pos, options)
        
        # Draw chapters
        for i, chapter in enumerate(chapters):
            # Calculate chapter position
            chapter_x = self.margin_x + (i * (chapter_width + chapter_spacing))
            
            # Determine chapter color based on status
            chapter_color = 'lightgreen'
            if 'status' in chapter and chapter['status']:
                status = chapter['status'].lower()
                if status == 'draft':
                    chapter_color = 'lightyellow'
                elif status == 'in_progress':
                    chapter_color = 'lightblue'
                elif status == 'review':
                    chapter_color = 'lightsalmon'
                elif status == 'completed':
                    chapter_color = 'lightgreen'
            
            # Draw chapter box
            chapter_rect = patches.Rectangle(
                (chapter_x, y_pos - chapter_height),
                chapter_width, chapter_height,
                linewidth=1, edgecolor='green', facecolor=chapter_color, alpha=0.7
            )
            ax.add_patch(chapter_rect)
            
            # Draw chapter number
            ax.text(chapter_x + chapter_width/2, y_pos - chapter_height/2, 
                    f"Ch {chapter['chapter_number']}", 
                    ha='center', va='center', fontsize=chapter_number_fontsize)
            
            # Draw word count if requested
            if options.show_word_count and 'word_count' in chapter and chapter['word_count']:
                # Format word count for display
                word_count = chapter['word_count']
                if word_count >= 1000 and is_small:
                    # Use abbreviated format for large numbers in small visualizations
                    word_count_text = f"{word_count/1000:.1f}K"
                else:
                    word_count_text = f"{word_count}"
                    
                ax.text(chapter_x + chapter_width/2, y_pos - chapter_height - 0.01, 
                        f"{word_count_text} words", 
                        ha='center', va='top', fontsize=word_count_fontsize)
    
    def _draw_chapters_grid(self, ax, chapters, y_pos, options):
        """
        Draw chapters in a grid layout for cases with many chapters.
        
        Args:
            ax: The matplotlib Axes object
            chapters: The chapters data
            y_pos: The y position to start drawing chapters
            options: The visualization options
        """
        # Determine if this is a small visualization
        is_small = hasattr(self, 'small_visualization') and self.small_visualization
        
        # Calculate grid dimensions
        num_chapters = len(chapters)
        cols = min(int(self.content_width * 20), 10)  # Maximum 10 columns
        rows = (num_chapters + cols - 1) // cols  # Ceiling division
        
        # Calculate cell dimensions
        cell_width = self.content_width / cols
        cell_height = 0.03 if is_small else 0.04
        cell_spacing_x = 0.002
        cell_spacing_y = 0.005
        
        # Font sizes
        chapter_number_fontsize = 5 if is_small else 6
        
        # Draw chapters
        for i, chapter in enumerate(chapters):
            # Calculate grid position
            col = i % cols
            row = i // cols
            
            # Calculate cell position
            cell_x = self.margin_x + (col * cell_width)
            cell_y = y_pos - (row * (cell_height + cell_spacing_y))
            
            # Determine chapter color based on status
            chapter_color = 'lightgreen'
            if 'status' in chapter and chapter['status']:
                status = chapter['status'].lower()
                if status == 'draft':
                    chapter_color = 'lightyellow'
                elif status == 'in_progress':
                    chapter_color = 'lightblue'
                elif status == 'review':
                    chapter_color = 'lightsalmon'
                elif status == 'completed':
                    chapter_color = 'lightgreen'
            
            # Draw chapter box
            chapter_rect = patches.Rectangle(
                (cell_x + cell_spacing_x/2, cell_y - cell_height),
                cell_width - cell_spacing_x, cell_height,
                linewidth=1, edgecolor='green', facecolor=chapter_color, alpha=0.7
            )
            ax.add_patch(chapter_rect)
            
            # Draw chapter number
            ax.text(cell_x + cell_width/2, cell_y - cell_height/2, 
                    f"Ch {chapter['chapter_number']}", 
                    ha='center', va='center', fontsize=chapter_number_fontsize)
    
    def _add_legend(self, ax, options):
        """
        Add a legend to the visualization.
        
        Args:
            ax: The matplotlib Axes object
            options: The visualization options
        """
        if options.show_status:
            # Determine if this is a small visualization
            is_small = hasattr(self, 'small_visualization') and self.small_visualization
            
            # Adjust legend based on visualization size
            if is_small:
                # For small visualizations, use a more compact legend
                legend_fontsize = 6
                legend_loc = 'upper right'
                
                # For very small visualizations, use abbreviated labels
                if options.width < 300 or options.height < 300:
                    legend_elements = [
                        patches.Patch(facecolor='lightyellow', edgecolor='green', alpha=0.7, label='Draft'),
                        patches.Patch(facecolor='lightblue', edgecolor='green', alpha=0.7, label='In Prog'),
                        patches.Patch(facecolor='lightsalmon', edgecolor='green', alpha=0.7, label='Review'),
                        patches.Patch(facecolor='lightgreen', edgecolor='green', alpha=0.7, label='Done')
                    ]
                else:
                    legend_elements = [
                        patches.Patch(facecolor='lightyellow', edgecolor='green', alpha=0.7, label='Draft'),
                        patches.Patch(facecolor='lightblue', edgecolor='green', alpha=0.7, label='In Progress'),
                        patches.Patch(facecolor='lightsalmon', edgecolor='green', alpha=0.7, label='Review'),
                        patches.Patch(facecolor='lightgreen', edgecolor='green', alpha=0.7, label='Completed')
                    ]
            else:
                # For normal visualizations, use standard legend
                legend_fontsize = 8
                legend_loc = 'upper right'
                legend_elements = [
                    patches.Patch(facecolor='lightyellow', edgecolor='green', alpha=0.7, label='Draft'),
                    patches.Patch(facecolor='lightblue', edgecolor='green', alpha=0.7, label='In Progress'),
                    patches.Patch(facecolor='lightsalmon', edgecolor='green', alpha=0.7, label='Review'),
                    patches.Patch(facecolor='lightgreen', edgecolor='green', alpha=0.7, label='Completed')
                ]
            
            # Add legend
            ax.legend(handles=legend_elements, loc=legend_loc, fontsize=legend_fontsize)


class CharacterRelationshipVisualizer(BaseVisualizer):
    """Visualizer for character relationships."""
    
    def __init__(self, data_provider: CharacterRelationshipDataProvider):
        """Initialize the visualizer."""
        super().__init__(data_provider)
    
    def render(self, options: Optional[CharacterRelationshipOptions] = None) -> plt.Figure:
        """
        Render the character relationship visualization.
        
        Args:
            options: Options for the visualization
            
        Returns:
            A matplotlib Figure object
        """
        # Get options
        if options is None:
            options = CharacterRelationshipOptions()
        
        # Get data
        data = self.data_provider.get_data(
            filter_characters=options.filter_characters,
            filter_relationship_types=options.filter_relationship_types
        )
        if 'error' in data:
            raise VisualizationError(f"Failed to get character relationship data: {data['error']}")
        
        # Extract data
        characters = data['characters']
        relationships = data['relationships']
        
        if not characters:
            raise VisualizationError("No characters found for visualization")

        # Handle single character case
        if len(characters) == 1:
            logger.info("Only one character found, creating single character visualization")
            return self._create_single_character_visualization(characters[0], options)
        
        # Create figure
        fig, ax = plt.subplots(figsize=(options.width / 100, options.height / 100), dpi=options.dpi)
        
        # Set title
        fig.suptitle("Character Relationships", fontsize=16, fontweight='bold')
        
        # Create network graph
        G = self._create_network_graph(characters, relationships)
        
        # Calculate layout
        pos = self._calculate_network_layout(G, options)
        
        # Draw network
        self._draw_network(ax, G, pos, characters, relationships, options)
        
        # Set axis properties
        ax.set_xlim(-1.2, 1.2)
        ax.set_ylim(-1.2, 1.2)
        ax.axis('off')
        
        # Add legend
        self._add_relationship_legend(ax, relationships, options)
        
        # Adjust layout
        plt.tight_layout()
        
        return fig
    
    def save(self, path: str, options: Optional[CharacterRelationshipOptions] = None) -> ImageVisualizationResult:
        """
        Save the character relationship visualization to a file.
        
        Args:
            path: Path to save the visualization
            options: Options for the visualization
            
        Returns:
            An ImageVisualizationResult object
        """
        # Get options
        if options is None:
            options = CharacterRelationshipOptions()
        
        # Ensure directory exists
        self._ensure_directory_exists(path)
        
        # Render the visualization
        fig = self.render(options)
        
        # Save the figure
        try:
            fig.savefig(path, dpi=options.dpi, format=options.output_format)
            plt.close(fig)
            
            # Get data for metadata
            data = self.data_provider.get_data()
            
            # Create result
            result = ImageVisualizationResult(
                file_path=path,
                format=options.output_format,
                visualization_type='character_relationships',
                metadata={
                    'novel_id': self.data_provider.novel_id,
                    'character_count': len(data.get('characters', [])),
                    'relationship_count': len(data.get('relationships', [])),
                    'options': options.to_dict()
                },
                title="Character Relationships",
                description="Visualization of character relationships and connections",
                width=options.width,
                height=options.height,
                dpi=options.dpi
            )
            
            return result
        except Exception as e:
            raise VisualizationError(f"Failed to save character relationship visualization: {e}")

    def _create_single_character_visualization(self, character: Dict, options: CharacterRelationshipOptions) -> plt.Figure:
        """
        Create a visualization for a single character.

        Args:
            character: Character data
            options: Visualization options

        Returns:
            A matplotlib Figure object
        """
        # Create figure
        fig, ax = plt.subplots(figsize=(options.width / 100, options.height / 100), dpi=options.dpi)

        # Set title
        fig.suptitle(f"Character Profile: {character['name']}", fontsize=16, fontweight='bold')

        # Create a simple character card visualization
        ax.text(0.5, 0.7, character['name'],
                horizontalalignment='center', verticalalignment='center',
                fontsize=20, fontweight='bold', transform=ax.transAxes)

        # Add role
        role = character.get('role', 'supporting').title()
        ax.text(0.5, 0.6, f"Role: {role}",
                horizontalalignment='center', verticalalignment='center',
                fontsize=14, transform=ax.transAxes)

        # Add description if available
        description = character.get('description', '')
        if description:
            # Wrap long descriptions
            import textwrap
            wrapped_desc = textwrap.fill(description, width=50)
            ax.text(0.5, 0.4, wrapped_desc,
                    horizontalalignment='center', verticalalignment='center',
                    fontsize=10, transform=ax.transAxes)

        # Add a note about single character
        ax.text(0.5, 0.2, "Note: Only one character found.\nAdd more characters to see relationships.",
                horizontalalignment='center', verticalalignment='center',
                fontsize=10, style='italic', color='gray', transform=ax.transAxes)

        # Remove axes
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')

        # Add a border
        from matplotlib.patches import Rectangle
        border = Rectangle((0.1, 0.1), 0.8, 0.8, linewidth=2, edgecolor='black', facecolor='none')
        ax.add_patch(border)

        plt.tight_layout()
        return fig

    def _create_network_graph(self, characters: List[Dict], relationships: List[Dict]) -> nx.Graph:
        """
        Create a NetworkX graph from character and relationship data.
        
        Args:
            characters: List of character data
            relationships: List of relationship data
            
        Returns:
            A NetworkX Graph object
        """
        G = nx.Graph()
        
        # Add nodes (characters)
        for character in characters:
            G.add_node(
                character['name'],
                role=character.get('role', 'supporting'),
                importance=character.get('importance', 5),
                description=character.get('description', '')
            )
        
        # Add edges (relationships)
        for relationship in relationships:
            source = relationship['source']
            target = relationship['target']
            
            # Only add edge if both characters exist in the graph
            if source in G.nodes and target in G.nodes:
                G.add_edge(
                    source,
                    target,
                    type=relationship.get('type', 'unknown'),
                    strength=relationship.get('strength', 5),
                    description=relationship.get('description', '')
                )
        
        return G
    
    def _calculate_network_layout(self, G: nx.Graph, options: CharacterRelationshipOptions) -> Dict[str, Tuple[float, float]]:
        """
        Calculate the layout positions for the network graph.
        
        Args:
            G: The NetworkX graph
            options: Visualization options
            
        Returns:
            A dictionary mapping node names to (x, y) positions
        """
        # Choose layout algorithm based on options
        if options.layout_algorithm == 'spring':
            pos = nx.spring_layout(G, k=1, iterations=50)
        elif options.layout_algorithm == 'circular':
            pos = nx.circular_layout(G)
        elif options.layout_algorithm == 'kamada_kawai':
            pos = nx.kamada_kawai_layout(G)
        elif options.layout_algorithm == 'spectral':
            pos = nx.spectral_layout(G)
        elif options.layout_algorithm == 'shell':
            pos = nx.shell_layout(G)
        elif options.layout_algorithm == 'spiral':
            pos = nx.spiral_layout(G)
        else:
            # Default to spring layout
            pos = nx.spring_layout(G, k=1, iterations=50)
        
        return pos
    
    def _draw_network(self, ax, G: nx.Graph, pos: Dict, characters: List[Dict], relationships: List[Dict], options: CharacterRelationshipOptions):
        """
        Draw the network graph.
        
        Args:
            ax: The matplotlib Axes object
            G: The NetworkX graph
            pos: Node positions
            characters: Character data
            relationships: Relationship data
            options: Visualization options
        """
        # Create character lookup for easy access
        char_lookup = {char['name']: char for char in characters}
        
        # Determine node sizes based on character importance
        node_sizes = []
        node_colors = []
        
        for node in G.nodes():
            char = char_lookup.get(node, {})
            importance = char.get('importance', 5)
            role = char.get('role', 'supporting')
            
            # Scale node size based on importance
            node_size = 100 + (importance * 50)  # Base size 100, up to 600
            node_sizes.append(node_size)
            
            # Color based on role
            if role == 'protagonist':
                node_colors.append('#FF6B6B')  # Red
            elif role == 'antagonist':
                node_colors.append('#4ECDC4')  # Teal
            elif role == 'supporting':
                node_colors.append('#45B7D1')  # Blue
            else:
                node_colors.append('#96CEB4')  # Green
        
        # Draw edges (relationships)
        edge_colors = []
        edge_widths = []
        
        for edge in G.edges(data=True):
            rel_type = edge[2].get('type', 'unknown')
            strength = edge[2].get('strength', 5)
            
            # Color based on relationship type
            if rel_type == 'family':
                edge_colors.append('#FF6B6B')  # Red
            elif rel_type == 'friend':
                edge_colors.append('#4ECDC4')  # Teal
            elif rel_type == 'enemy':
                edge_colors.append('#FF8E53')  # Orange
            elif rel_type == 'lover':
                edge_colors.append('#FF69B4')  # Pink
            else:
                edge_colors.append('#95A5A6')  # Gray
            
            # Width based on strength
            edge_width = max(0.5, strength / 2)  # Minimum 0.5, maximum 5
            edge_widths.append(edge_width)
        
        # Draw edges
        nx.draw_networkx_edges(
            G, pos, ax=ax,
            width=edge_widths,
            edge_color=edge_colors,
            alpha=0.6
        )
        
        # Draw nodes
        nx.draw_networkx_nodes(
            G, pos, ax=ax,
            node_size=node_sizes,
            node_color=node_colors,
            alpha=0.8,
            edgecolors='black',
            linewidths=1
        )
        
        # Draw labels if requested
        if options.show_labels:
            # Determine font size based on visualization size
            font_size = 8 if options.width < 600 else 10
            
            nx.draw_networkx_labels(
                G, pos, ax=ax,
                font_size=font_size,
                font_family='sans-serif',
                font_weight='bold'
            )
    
    def _add_relationship_legend(self, ax, relationships: List[Dict], options: CharacterRelationshipOptions):
        """
        Add a legend for relationship types and character roles.
        
        Args:
            ax: The matplotlib Axes object
            relationships: Relationship data
            options: Visualization options
        """
        # Get unique relationship types
        rel_types = set()
        for rel in relationships:
            rel_types.add(rel.get('type', 'unknown'))
        
        # Create legend elements for relationship types
        rel_legend_elements = []
        for rel_type in sorted(rel_types):
            if rel_type == 'family':
                color = '#FF6B6B'
            elif rel_type == 'friend':
                color = '#4ECDC4'
            elif rel_type == 'enemy':
                color = '#FF8E53'
            elif rel_type == 'lover':
                color = '#FF69B4'
            else:
                color = '#95A5A6'
            
            rel_legend_elements.append(
                plt.Line2D([0], [0], color=color, lw=2, label=rel_type.title())
            )
        
        # Create legend elements for character roles
        role_legend_elements = [
            plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='#FF6B6B', 
                      markersize=8, label='Protagonist'),
            plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='#4ECDC4', 
                      markersize=8, label='Antagonist'),
            plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='#45B7D1', 
                      markersize=8, label='Supporting'),
        ]
        
        # Combine legend elements
        all_legend_elements = role_legend_elements + rel_legend_elements
        
        # Add legend
        if all_legend_elements:
            font_size = 6 if options.width < 600 else 8
            ax.legend(
                handles=all_legend_elements,
                loc='upper left',
                fontsize=font_size,
                frameon=True,
                fancybox=True,
                shadow=True
            )

class TimelineVisualizer(BaseVisualizer):
    """Visualizer for story timeline."""
    
    def __init__(self, data_provider: TimelineDataProvider):
        """Initialize the visualizer."""
        super().__init__(data_provider)
    
    def render(self, options: Optional[TimelineOptions] = None) -> plt.Figure:
        """
        Render the timeline visualization.
        
        Args:
            options: Options for the visualization
            
        Returns:
            A matplotlib Figure object
        """
        # Get options
        if options is None:
            options = TimelineOptions()
        
        # Get data
        data = self.data_provider.get_data(
            time_unit=options.time_unit,
            include_flashbacks=options.highlight_flashbacks
        )
        if 'error' in data:
            raise VisualizationError(f"Failed to get timeline data: {data['error']}")
        
        # Extract data
        timeline_items = data['timeline_items']
        time_unit = data['time_unit']
        
        if not timeline_items:
            raise VisualizationError("No timeline items found for visualization")
        
        # Create figure
        fig, ax = plt.subplots(figsize=(options.width / 100, options.height / 100), dpi=options.dpi)
        
        # Set title
        fig.suptitle("Story Timeline", fontsize=16, fontweight='bold')
        
        # Draw timeline
        self._draw_timeline(ax, timeline_items, time_unit, options)
        
        # Set axis properties
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
        
        # Add legend
        self._add_legend(ax, timeline_items, options)
        
        # Adjust layout
        plt.tight_layout()
        
        return fig
    
    def save(self, path: str, options: Optional[TimelineOptions] = None) -> ImageVisualizationResult:
        """
        Save the timeline visualization to a file.
        
        Args:
            path: Path to save the visualization
            options: Options for the visualization
            
        Returns:
            An ImageVisualizationResult object
        """
        # Get options
        if options is None:
            options = TimelineOptions()
        
        # Ensure directory exists
        self._ensure_directory_exists(path)
        
        # Render the visualization
        fig = self.render(options)
        
        # Save the figure
        try:
            fig.savefig(path, dpi=options.dpi, format=options.output_format)
            plt.close(fig)
            
            # Get data for metadata
            data = self.data_provider.get_data()
            
            # Create result
            result = ImageVisualizationResult(
                file_path=path,
                format=options.output_format,
                visualization_type='timeline',
                metadata={
                    'novel_id': self.data_provider.novel_id,
                    'item_count': len(data.get('timeline_items', [])),
                    'time_unit': data.get('time_unit', 'chapter'),
                    'options': options.to_dict()
                },
                title="Story Timeline",
                description="Visualization of the story's chronological events and chapters",
                width=options.width,
                height=options.height,
                dpi=options.dpi
            )
            
            return result
        except Exception as e:
            raise VisualizationError(f"Failed to save timeline visualization: {e}")
    
    def _draw_timeline(self, ax, timeline_items: List[Dict], time_unit: str, options: TimelineOptions):
        """
        Draw the timeline.
        
        Args:
            ax: The matplotlib Axes object
            timeline_items: The timeline items data
            time_unit: The time unit used for positioning
            options: The visualization options
        """
        # Calculate timeline dimensions
        timeline_y = 0.5
        timeline_height = 0.01
        item_radius = 0.01
        
        # Draw the main timeline line
        ax.plot([0.1, 0.9], [timeline_y, timeline_y], 'k-', linewidth=2)
        
        # Sort items by time position
        sorted_items = sorted(timeline_items, key=lambda x: x.get('time_position', 0))
        
        # Get min and max time positions
        min_pos = sorted_items[0].get('time_position', 0)
        max_pos = sorted_items[-1].get('time_position', 1)
        
        # Avoid division by zero
        if min_pos == max_pos:
            max_pos = min_pos + 1
        
        # Calculate position scaling
        scale = 0.8 / (max_pos - min_pos)
        offset = 0.1
        
        # Draw timeline items
        for i, item in enumerate(sorted_items):
            # Calculate x position
            time_pos = item.get('time_position', i)
            x_pos = offset + (time_pos - min_pos) * scale
            
            # Determine item type and properties
            item_type = item.get('type', 'chapter')
            is_flashback = item.get('is_flashback', False)
            
            # Determine marker properties based on item type
            if item_type == 'chapter':
                marker_color = 'blue'
                marker_size = 10
                text_offset = 0.05
                text_align = 'bottom'
                text_fontsize = 8
            else:  # event
                marker_color = 'red'
                marker_size = 8
                text_offset = -0.05
                text_align = 'top'
                text_fontsize = 7
            
            # Adjust for flashbacks
            if is_flashback and options.highlight_flashbacks:
                marker_color = 'purple'
                marker_style = 's'  # square marker
            else:
                marker_style = 'o'  # circle marker
            
            # Draw marker
            ax.plot(x_pos, timeline_y, marker=marker_style, markersize=marker_size, 
                   color=marker_color, markeredgecolor='black', zorder=3)
            
            # Draw item label
            label = f"Ch {item['chapter_number']}" if item_type == 'chapter' else item.get('title', 'Event')
            
            # Alternate label positions to avoid overlap
            if i % 2 == 0:
                y_pos = timeline_y + text_offset
                va = 'bottom'
            else:
                y_pos = timeline_y - text_offset
                va = 'top'
            
            ax.text(x_pos, y_pos, label, ha='center', va=va, 
                   fontsize=text_fontsize, fontweight='bold')
            
            # Draw description if available
            if 'summary' in item and item['summary'] and item_type == 'chapter':
                summary = item['summary']
                if len(summary) > 30:
                    summary = summary[:27] + "..."
                ax.text(x_pos, y_pos + (0.03 if i % 2 == 0 else -0.03), 
                       summary, ha='center', va=va, fontsize=6, 
                       wrap=True, alpha=0.7)
        
        # Add time unit label
        ax.text(0.5, 0.1, f"Timeline Unit: {time_unit.title()}", 
               ha='center', va='center', fontsize=10, 
               bbox=dict(facecolor='white', alpha=0.7, boxstyle='round,pad=0.5'))
        
        # Add chapter markers if requested
        if options.show_chapter_boundaries:
            self._add_chapter_markers(ax, timeline_items, min_pos, max_pos, scale, offset, timeline_y)
    
    def _add_chapter_markers(self, ax, timeline_items: List[Dict], min_pos: float, max_pos: float, 
                           scale: float, offset: float, timeline_y: float):
        """
        Add chapter boundary markers to the timeline.
        
        Args:
            ax: The matplotlib Axes object
            timeline_items: The timeline items data
            min_pos: Minimum time position
            max_pos: Maximum time position
            scale: Position scaling factor
            offset: Position offset
            timeline_y: Y-position of the timeline
        """
        # Get chapter items
        chapter_items = [item for item in timeline_items if item.get('type', 'chapter') == 'chapter']
        
        # Sort by chapter number
        chapter_items = sorted(chapter_items, key=lambda x: x.get('chapter_number', 0))
        
        # Draw chapter boundaries
        for i, chapter in enumerate(chapter_items):
            # Skip the first chapter
            if i == 0:
                continue
                
            # Calculate x position
            time_pos = chapter.get('time_position', i)
            x_pos = offset + (time_pos - min_pos) * scale
            
            # Draw vertical line
            ax.axvline(x=x_pos, ymin=0.45, ymax=0.55, color='gray', linestyle='--', alpha=0.5)
    
    def _add_legend(self, ax, timeline_items: List[Dict], options: TimelineOptions):
        """
        Add a legend to the visualization.
        
        Args:
            ax: The matplotlib Axes object
            timeline_items: The timeline items data
            options: The visualization options
        """
        # Create legend elements
        legend_elements = [
            plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='blue', 
                      markersize=8, label='Chapter'),
            plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='red', 
                      markersize=8, label='Event')
        ]
        
        # Add flashback element if needed
        has_flashbacks = any(item.get('is_flashback', False) for item in timeline_items)
        if has_flashbacks and options.highlight_flashbacks:
            legend_elements.append(
                plt.Line2D([0], [0], marker='s', color='w', markerfacecolor='purple', 
                          markersize=8, label='Flashback')
            )
        
        # Add legend
        ax.legend(
            handles=legend_elements,
            loc='upper right',
            fontsize=8,
            frameon=True,
            fancybox=True
        )
class WorldMapVisualizer(BaseVisualizer):
    """Visualizer for world map."""
    
    def __init__(self, data_provider: WorldMapDataProvider):
        """Initialize the visualizer."""
        super().__init__(data_provider)
    
    def render(self, options: Optional[WorldMapOptions] = None) -> plt.Figure:
        """
        Render the world map visualization.
        
        Args:
            options: Options for the visualization
            
        Returns:
            A matplotlib Figure object
        """
        # Get options
        if options is None:
            options = WorldMapOptions()
        
        # Get data
        data = self.data_provider.get_data(
            include_paths=options.show_paths,
            include_regions=options.show_regions
        )
        if 'error' in data:
            raise VisualizationError(f"Failed to get world map data: {data['error']}")
        
        # Extract data
        locations = data['locations']
        paths = data['paths']
        regions = data['regions']
        world_properties = data['world_properties']
        
        if not locations:
            logger.warning("No locations found, creating a placeholder world map")
            return self._create_placeholder_map(options)
        
        # Create figure
        fig, ax = plt.subplots(figsize=(options.width / 100, options.height / 100), dpi=options.dpi)
        
        # Set title
        world_name = world_properties.get('name', 'World Map')
        fig.suptitle(f"{world_name}", fontsize=16, fontweight='bold')
        
        # Draw map
        self._draw_map(ax, locations, paths, regions, world_properties, options)
        
        # Set axis properties
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
        
        # Add legend
        self._add_legend(ax, locations, paths, regions, options)
        
        # Adjust layout
        plt.tight_layout()
        
        return fig    
  
    def save(self, path: str, options: Optional[WorldMapOptions] = None) -> ImageVisualizationResult:
        """
        Save the world map visualization to a file.
        
        Args:
            path: Path to save the visualization
            options: Options for the visualization
            
        Returns:
            An ImageVisualizationResult object
        """
        # Get options
        if options is None:
            options = WorldMapOptions()
        
        # Ensure directory exists
        self._ensure_directory_exists(path)
        
        # Render the visualization
        fig = self.render(options)
        
        # Save the figure
        try:
            fig.savefig(path, dpi=options.dpi, format=options.output_format)
            plt.close(fig)
            
            # Get data for metadata
            data = self.data_provider.get_data()
            world_properties = data.get('world_properties', {})
            
            # Create result
            result = ImageVisualizationResult(
                file_path=path,
                format=options.output_format,
                visualization_type='world_map',
                metadata={
                    'novel_id': self.data_provider.novel_id,
                    'world_name': world_properties.get('name', 'Unknown World'),
                    'location_count': len(data.get('locations', [])),
                    'path_count': len(data.get('paths', [])),
                    'region_count': len(data.get('regions', [])),
                    'options': options.to_dict()
                },
                title=f"World Map: {world_properties.get('name', 'Unknown World')}",
                description=f"Visualization of the world map for '{world_properties.get('name', 'Unknown World')}'",
                width=options.width,
                height=options.height,
                dpi=options.dpi
            )
            
            return result
        except Exception as e:
            raise VisualizationError(f"Failed to save world map visualization: {e}")

    def _create_placeholder_map(self, options: WorldMapOptions) -> plt.Figure:
        """创建占位符世界地图"""
        # Create figure
        fig, ax = plt.subplots(figsize=(options.width / 100, options.height / 100), dpi=options.dpi)

        # Set title
        fig.suptitle("World Map - No Data Available", fontsize=16, fontweight='bold')

        # Draw a simple placeholder
        ax.text(0.5, 0.6, "World Map",
                horizontalalignment='center', verticalalignment='center',
                fontsize=24, fontweight='bold', transform=ax.transAxes)

        ax.text(0.5, 0.4, "No location data available for this novel.\nAdd locations to see the world map.",
                horizontalalignment='center', verticalalignment='center',
                fontsize=12, style='italic', color='gray', transform=ax.transAxes)

        # Draw a simple world outline
        import numpy as np
        theta = np.linspace(0, 2*np.pi, 100)
        x = 0.5 + 0.3 * np.cos(theta)
        y = 0.5 + 0.2 * np.sin(theta)
        ax.plot(x, y, 'b-', alpha=0.3, linewidth=2)

        # Add some decorative elements
        ax.scatter([0.3, 0.7, 0.5], [0.3, 0.7, 0.5], s=100, c='lightblue', alpha=0.5, marker='o')

        # Set limits and remove axes
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')

        plt.tight_layout()
        return fig
    
    def _draw_map(self, ax, locations: List[Dict], paths: List[Dict], regions: List[Dict], 
                world_properties: Dict, options: WorldMapOptions):
        """
        Draw the world map.
        
        Args:
            ax: The matplotlib Axes object
            locations: The locations data
            paths: The paths data
            regions: The regions data
            world_properties: The world properties data
            options: The visualization options
        """
        # Draw background
        self._draw_background(ax, options)
        
        # Draw regions if requested
        if options.show_regions and regions:
            self._draw_regions(ax, regions, locations)
        
        # Draw paths if requested
        if options.show_paths and paths:
            self._draw_paths(ax, paths, locations)
        
        # Draw locations if requested
        if options.show_locations:
            self._draw_locations(ax, locations)
        
        # Add world description
        description = world_properties.get('description', '')
        if description:
            ax.text(0.5, 0.05, description, 
                   ha='center', va='center', fontsize=8, 
                   wrap=True, alpha=0.7,
                   bbox=dict(facecolor='white', alpha=0.7, boxstyle='round,pad=0.5'))
    
    def _draw_background(self, ax, options: WorldMapOptions):
        """
        Draw the map background.
        
        Args:
            ax: The matplotlib Axes object
            options: The visualization options
        """
        # Check if a custom background image is provided
        if options.background_image and os.path.exists(options.background_image):
            try:
                # Load the background image
                from PIL import Image
                img = Image.open(options.background_image)
                
                # Display the image as background
                ax.imshow(img, extent=[0, 1, 0, 1], aspect='auto', alpha=0.5)
                return
            except Exception as e:
                logger.warning(f"Failed to load background image: {e}")
        
        # Draw a default background
        # Create a gradient background
        import matplotlib.colors as mcolors
        
        # Create gradient colors
        colors = [(0.9, 0.9, 1), (0.8, 0.8, 0.9)]  # Light blue to slightly darker blue
        cmap = mcolors.LinearSegmentedColormap.from_list('ocean', colors, N=100)
        
        # Create a gradient mesh
        x = np.linspace(0, 1, 100)
        y = np.linspace(0, 1, 100)
        X, Y = np.meshgrid(x, y)
        Z = Y  # Gradient based on Y-coordinate
        
        # Plot the gradient
        ax.pcolormesh(X, Y, Z, cmap=cmap, shading='auto', alpha=0.3)
        
        # Add a border
        ax.plot([0, 1, 1, 0, 0], [0, 0, 1, 1, 0], 'k-', linewidth=1, alpha=0.5)    
   
    def _draw_locations(self, ax, locations: List[Dict]):
        """
        Draw locations on the map.
        
        Args:
            ax: The matplotlib Axes object
            locations: The locations data
        """
        # Create a colormap for location importance
        import matplotlib.cm as cm
        cmap = cm.get_cmap('viridis')
        
        # Find min and max importance for normalization
        importances = [loc.get('importance', 5) for loc in locations]
        min_importance = min(importances) if importances else 1
        max_importance = max(importances) if importances else 10
        
        # Avoid division by zero
        if min_importance == max_importance:
            max_importance = min_importance + 1
        
        # Draw each location
        for location in locations:
            # Get location properties
            name = location.get('name', 'Unknown')
            x = location.get('x', 0.5)
            y = location.get('y', 0.5)
            importance = location.get('importance', 5)
            
            # Normalize importance for color and size
            norm_importance = (importance - min_importance) / (max_importance - min_importance)
            color = cmap(norm_importance)
            size = 100 + (norm_importance * 200)  # Size between 100 and 300
            
            # Draw location marker
            ax.scatter(x, y, s=size, c=[color], alpha=0.7, edgecolors='black', zorder=10)
            
            # Draw location name
            ax.text(x, y + 0.02, name, 
                   ha='center', va='bottom', fontsize=8, fontweight='bold',
                   bbox=dict(facecolor='white', alpha=0.7, boxstyle='round,pad=0.1'))
    
    def _draw_paths(self, ax, paths: List[Dict], locations: List[Dict]):
        """
        Draw paths between locations.
        
        Args:
            ax: The matplotlib Axes object
            paths: The paths data
            locations: The locations data
        """
        # Create a lookup for locations by ID
        location_lookup = {loc.get('id'): loc for loc in locations}
        
        # Draw each path
        for path in paths:
            # Get path properties
            source_id = path.get('source_id')
            target_id = path.get('target_id')
            path_type = path.get('type', 'path')
            
            # Skip if source or target is missing
            if source_id not in location_lookup or target_id not in location_lookup:
                continue
            
            # Get source and target locations
            source = location_lookup[source_id]
            target = location_lookup[target_id]
            
            # Get coordinates
            x1 = source.get('x', 0.5)
            y1 = source.get('y', 0.5)
            x2 = target.get('x', 0.5)
            y2 = target.get('y', 0.5)
            
            # Determine path style based on type
            if path_type == 'road':
                linestyle = '-'
                linewidth = 2
                color = 'brown'
            elif path_type == 'river':
                linestyle = '-'
                linewidth = 2
                color = 'blue'
            elif path_type == 'border':
                linestyle = '--'
                linewidth = 2
                color = 'red'
            else:  # default path
                linestyle = ':'
                linewidth = 1
                color = 'gray'
            
            # Draw path
            ax.plot([x1, x2], [y1, y2], 
                   linestyle=linestyle, linewidth=linewidth, 
                   color=color, alpha=0.7, zorder=5)
    
    def _draw_regions(self, ax, regions: List[Dict], locations: List[Dict]):
        """
        Draw regions on the map.
        
        Args:
            ax: The matplotlib Axes object
            regions: The regions data
            locations: The locations data
        """
        # Create a lookup for locations by ID
        location_lookup = {loc.get('id'): loc for loc in locations}
        
        # Create a colormap for regions
        import matplotlib.cm as cm
        cmap = cm.get_cmap('tab10')
        
        # Draw each region
        for i, region in enumerate(regions):
            # Get region properties
            name = region.get('name', f'Region {i+1}')
            region_locations = region.get('locations', [])
            
            # Skip if no locations in this region
            if not region_locations:
                continue
            
            # Get coordinates of locations in this region
            points = []
            for loc_id in region_locations:
                if loc_id in location_lookup:
                    loc = location_lookup[loc_id]
                    x = loc.get('x', 0.5)
                    y = loc.get('y', 0.5)
                    points.append((x, y))
            
            # Skip if not enough points to form a polygon
            if len(points) < 3:
                continue
            
            # Create a convex hull around the points
            from scipy.spatial import ConvexHull
            try:
                hull = ConvexHull(points)
                hull_points = [points[i] for i in hull.vertices]
                
                # Extract x and y coordinates
                hull_x = [p[0] for p in hull_points]
                hull_y = [p[1] for p in hull_points]
                
                # Close the polygon
                hull_x.append(hull_x[0])
                hull_y.append(hull_y[0])
                
                # Draw region as a polygon
                color = cmap(i % 10)
                ax.fill(hull_x, hull_y, alpha=0.2, color=color, edgecolor=color, linewidth=2, zorder=1)
                
                # Add region name at centroid
                centroid_x = sum(hull_x) / len(hull_x)
                centroid_y = sum(hull_y) / len(hull_y)
                ax.text(centroid_x, centroid_y, name, 
                       ha='center', va='center', fontsize=10, fontweight='bold',
                       color=color, alpha=0.7)
            except Exception as e:
                logger.warning(f"Failed to create convex hull for region {name}: {e}")
    
    def _add_legend(self, ax, locations: List[Dict], paths: List[Dict], regions: List[Dict], options: WorldMapOptions):
        """
        Add a legend to the visualization.
        
        Args:
            ax: The matplotlib Axes object
            locations: The locations data
            paths: The paths data
            regions: The regions data
            options: The visualization options
        """
        legend_elements = []
        
        # Add location legend
        if options.show_locations:
            legend_elements.append(
                plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='blue', 
                          markersize=8, label='Location')
            )
        
        # Add path legend
        if options.show_paths and paths:
            # Get unique path types
            path_types = set(path.get('type', 'path') for path in paths)
            
            for path_type in sorted(path_types):
                if path_type == 'road':
                    legend_elements.append(
                        plt.Line2D([0], [0], color='brown', linewidth=2, label='Road')
                    )
                elif path_type == 'river':
                    legend_elements.append(
                        plt.Line2D([0], [0], color='blue', linewidth=2, label='River')
                    )
                elif path_type == 'border':
                    legend_elements.append(
                        plt.Line2D([0], [0], color='red', linestyle='--', linewidth=2, label='Border')
                    )
                else:
                    legend_elements.append(
                        plt.Line2D([0], [0], color='gray', linestyle=':', linewidth=1, label='Path')
                    )
        
        # Add region legend
        if options.show_regions and regions:
            legend_elements.append(
                patches.Patch(facecolor='blue', alpha=0.2, label='Region')
            )
        
        # Add legend if we have elements
        if legend_elements:
            ax.legend(
                handles=legend_elements,
                loc='upper right',
                fontsize=8,
                frameon=True,
                fancybox=True
            )
            
class CharacterArcVisualizer(BaseVisualizer):
    """Visualizer for character arcs."""
    
    def __init__(self, data_provider: CharacterArcDataProvider):
        """Initialize the visualizer."""
        super().__init__(data_provider)
    
    def render(self, options: Optional[CharacterArcOptions] = None) -> plt.Figure:
        """
        Render the character arc visualization.
        
        Args:
            options: Options for the visualization
            
        Returns:
            A matplotlib Figure object
        """
        # Get options
        if options is None:
            options = CharacterArcOptions()
        
        # Get data
        data = self.data_provider.get_data(
            characters=options.characters,
            metrics=options.metrics,
            normalize=options.normalize_values
        )
        if 'error' in data:
            raise VisualizationError(f"Failed to get character arc data: {data['error']}")
        
        # Extract data
        characters = data['characters']
        chapters = data['chapters']
        metrics = data['metrics']
        
        if not characters:
            raise VisualizationError("No characters found for visualization")
        
        if not chapters:
            raise VisualizationError("No chapters found for visualization")
        
        # Create figure
        fig, ax = plt.subplots(figsize=(options.width / 100, options.height / 100), dpi=options.dpi)
        
        # Set title
        fig.suptitle("Character Arcs", fontsize=16, fontweight='bold')
        
        # Check if we should use multi-metric visualization
        if len(metrics) > 1:
            # Draw multi-metric character arcs
            self._draw_multi_metric_arcs(ax, characters, chapters, metrics, options)
        else:
            # Draw single-metric character arcs
            self._draw_character_arcs(ax, characters, chapters, metrics, options)
            
            # Set axis properties
            ax.set_xlim(0, len(chapters) + 1)
            ax.set_ylim(0, 1.1)
            
            # Add legend
            self._add_legend(ax, characters, options)
        
        # Adjust layout
        plt.tight_layout()
        
        return fig
    
    def save(self, path: str, options: Optional[CharacterArcOptions] = None) -> ImageVisualizationResult:
        """
        Save the character arc visualization to a file.
        
        Args:
            path: Path to save the visualization
            options: Options for the visualization
            
        Returns:
            An ImageVisualizationResult object
        """
        # Get options
        if options is None:
            options = CharacterArcOptions()
        
        # Ensure directory exists
        self._ensure_directory_exists(path)
        
        # Render the visualization
        fig = self.render(options)
        
        # Save the figure
        try:
            fig.savefig(path, dpi=options.dpi, format=options.output_format)
            plt.close(fig)
            
            # Get data for metadata
            data = self.data_provider.get_data()
            
            # Create result
            result = ImageVisualizationResult(
                file_path=path,
                format=options.output_format,
                visualization_type='character_arcs',
                metadata={
                    'novel_id': self.data_provider.novel_id,
                    'character_count': len(data.get('characters', [])),
                    'chapter_count': len(data.get('chapters', [])),
                    'metrics': data.get('metrics', []),
                    'options': options.to_dict()
                },
                title="Character Arcs",
                description="Visualization of character development arcs throughout the story",
                width=options.width,
                height=options.height,
                dpi=options.dpi
            )
            
            return result
        except Exception as e:
            raise VisualizationError(f"Failed to save character arc visualization: {e}")
    
    def _draw_character_arcs(self, ax, characters: List[Dict], chapters: List[Dict], metrics: List[str], options: CharacterArcOptions):
        """
        Draw character arcs.
        
        Args:
            ax: The matplotlib Axes object
            characters: The characters data
            chapters: The chapters data
            metrics: The metrics to visualize
            options: The visualization options
        """
        # Set up x-axis
        chapter_numbers = [ch['number'] for ch in chapters]
        ax.set_xticks(chapter_numbers)
        ax.set_xticklabels([f"Ch {num}" for num in chapter_numbers], rotation=45, ha='right')
        ax.set_xlabel('Chapters')
        
        # Set up y-axis
        ax.set_ylabel('Character Development')
        ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
        ax.set_yticklabels(['0', '0.25', '0.5', '0.75', '1.0'])
        ax.grid(True, linestyle='--', alpha=0.7)
        
        # Choose a metric to visualize
        # If multiple metrics are available, use the first one
        metric = metrics[0] if metrics else 'emotional_state'
        
        # Create a colormap for characters
        import matplotlib.cm as cm
        cmap = cm.get_cmap('tab10')
        
        # Draw character arcs
        for i, character in enumerate(characters):
            # Get character properties
            name = character['name']
            development = character['development']
            
            # Skip if no development data
            if not development:
                continue
            
            # Extract x and y values for the plot
            x_values = [point['chapter_number'] for point in development]
            y_values = [point['metrics'].get(metric, 0.5) for point in development]
            
            # Draw line
            color = cmap(i % 10)
            ax.plot(x_values, y_values, '-o', label=name, color=color, linewidth=2, markersize=6)
            
            # Add character name at the end of the line
            if y_values:
                ax.text(x_values[-1] + 0.1, y_values[-1], name, 
                       color=color, fontweight='bold', va='center')
        
        # Add chapter markers if requested
        if options.show_chapter_markers:
            for chapter in chapters:
                chapter_num = chapter['number']
                ax.axvline(x=chapter_num, color='gray', linestyle='--', alpha=0.3)
        
        # Add metric name as subtitle
        metric_title = metric.replace('_', ' ').title()
        ax.set_title(f"Metric: {metric_title}", fontsize=12)
    
    def _add_legend(self, ax, characters: List[Dict], options: CharacterArcOptions):
        """
        Add a legend to the visualization.
        
        Args:
            ax: The matplotlib Axes object
            characters: The characters data
            options: The visualization options
        """
        # Create a colormap for characters
        import matplotlib.cm as cm
        cmap = cm.get_cmap('tab10')
        
        # Create legend elements for characters
        legend_elements = []
        for i, character in enumerate(characters):
            color = cmap(i % 10)
            legend_elements.append(
                plt.Line2D([0], [0], color=color, lw=2, label=character['name'])
            )
        
        # Add legend if we have elements
        if legend_elements:
            ax.legend(
                handles=legend_elements,
                loc='upper left',
                fontsize=8,
                frameon=True,
                fancybox=True
            )    
            
    def _draw_multi_metric_arcs(self, ax, characters: List[Dict], chapters: List[Dict], metrics: List[str], options: CharacterArcOptions):
        """
        Draw character arcs with multiple metrics.
        
        Args:
            ax: The matplotlib Axes object
            characters: The characters data
            chapters: The chapters data
            metrics: The metrics to visualize
            options: The visualization options
        """
        # Create a figure with subplots for each metric
        fig = ax.figure
        fig.clear()
        
        # Determine subplot layout
        num_metrics = len(metrics)
        if num_metrics <= 1:
            # If only one metric, use the standard drawing method
            ax = fig.add_subplot(111)
            self._draw_character_arcs(ax, characters, chapters, metrics, options)
            return
        
        # Calculate subplot grid dimensions
        if num_metrics <= 2:
            rows, cols = 1, num_metrics
        elif num_metrics <= 4:
            rows, cols = 2, 2
        elif num_metrics <= 6:
            rows, cols = 2, 3
        else:
            rows, cols = 3, 3
            # Limit to 9 metrics
            metrics = metrics[:9]
            num_metrics = min(num_metrics, 9)
        
        # Create subplots
        axes = []
        for i in range(num_metrics):
            ax = fig.add_subplot(rows, cols, i + 1)
            axes.append(ax)
            
            # Draw character arc for this metric
            self._draw_single_metric_arc(ax, characters, chapters, [metrics[i]], options)
            
            # Set title for this subplot
            metric_title = metrics[i].replace('_', ' ').title()
            ax.set_title(f"{metric_title}", fontsize=10)
        
        # Add a common legend
        self._add_legend(axes[0], characters, options)
        
        # Adjust layout
        fig.tight_layout()
    
    def _draw_single_metric_arc(self, ax, characters: List[Dict], chapters: List[Dict], metrics: List[str], options: CharacterArcOptions):
        """
        Draw character arc for a single metric.
        
        Args:
            ax: The matplotlib Axes object
            characters: The characters data
            chapters: The chapters data
            metrics: The metric to visualize (list with one element)
            options: The visualization options
        """
        # Set up x-axis
        chapter_numbers = [ch['number'] for ch in chapters]
        ax.set_xticks(chapter_numbers)
        ax.set_xticklabels([f"{num}" for num in chapter_numbers], rotation=45, ha='right', fontsize=8)
        
        # Set up y-axis
        ax.set_yticks([0, 0.5, 1.0])
        ax.set_yticklabels(['0', '0.5', '1.0'], fontsize=8)
        ax.grid(True, linestyle='--', alpha=0.7)
        
        # Choose the metric to visualize
        metric = metrics[0] if metrics else 'emotional_state'
        
        # Create a colormap for characters
        import matplotlib.cm as cm
        cmap = cm.get_cmap('tab10')
        
        # Draw character arcs
        for i, character in enumerate(characters):
            # Get character properties
            name = character['name']
            development = character['development']
            
            # Skip if no development data
            if not development:
                continue
            
            # Extract x and y values for the plot
            x_values = [point['chapter_number'] for point in development]
            y_values = [point['metrics'].get(metric, 0.5) for point in development]
            
            # Draw line
            color = cmap(i % 10)
            ax.plot(x_values, y_values, '-o', color=color, linewidth=1.5, markersize=4)
        
        # Add chapter markers if requested
        if options.show_chapter_markers:
            for chapter in chapters:
                chapter_num = chapter['number']
                ax.axvline(x=chapter_num, color='gray', linestyle='--', alpha=0.3)
    
    def get_genre_metrics(self, genre: str) -> List[str]:
        """
        Get recommended metrics for a specific genre.
        
        Args:
            genre: The genre name
            
        Returns:
            A list of recommended metrics for the genre
        """
        # Define genre-specific metrics
        genre_metrics = {
            'fantasy': ['power', 'magical_ability', 'courage', 'wisdom', 'honor'],
            'sci_fi': ['technology_mastery', 'knowledge', 'adaptation', 'survival', 'humanity'],
            'romance': ['emotional_connection', 'vulnerability', 'trust', 'passion', 'commitment'],
            'mystery': ['deduction_skill', 'suspicion', 'danger', 'knowledge', 'determination'],
            'thriller': ['fear', 'danger', 'resilience', 'paranoia', 'determination'],
            'horror': ['fear', 'sanity', 'survival', 'knowledge', 'corruption'],
            'adventure': ['courage', 'resourcefulness', 'physical_prowess', 'leadership', 'adaptability'],
            'historical': ['knowledge', 'status', 'influence', 'wealth', 'honor'],
            'literary': ['self_awareness', 'emotional_depth', 'moral_complexity', 'wisdom', 'connection'],
            'young_adult': ['identity', 'independence', 'confidence', 'relationships', 'purpose']
        }
        
        # Convert genre to lowercase and remove spaces
        genre_key = genre.lower().replace(' ', '_')
        
        # Return metrics for the genre, or default metrics if genre not found
        return genre_metrics.get(genre_key, ['emotional_state', 'power', 'morality', 'knowledge', 'relationships'])
        
class ThemeAnalysisVisualizer(BaseVisualizer):
    """Visualizer for theme analysis."""
    
    def __init__(self, data_provider: ThemeAnalysisDataProvider):
        """Initialize the visualizer."""
        super().__init__(data_provider)
    
    def render(self, options: Optional[ThemeAnalysisOptions] = None) -> plt.Figure:
        """
        Render the theme analysis visualization.
        
        Args:
            options: Options for the visualization
            
        Returns:
            A matplotlib Figure object
        """
        # Get options
        if options is None:
            options = ThemeAnalysisOptions()
        
        # Get data
        data = self.data_provider.get_data(
            themes=options.themes,
            normalize=options.normalize_values
        )
        if 'error' in data:
            raise VisualizationError(f"Failed to get theme analysis data: {data['error']}")
        
        # Extract data
        themes = data['themes']
        chapters = data['chapters']
        
        if not themes:
            raise VisualizationError("No themes found for visualization")
        
        if not chapters:
            raise VisualizationError("No chapters found for visualization")
        
        # Create figure
        fig, ax = plt.subplots(figsize=(options.width / 100, options.height / 100), dpi=options.dpi)
        
        # Set title
        fig.suptitle("Theme Analysis", fontsize=16, fontweight='bold')
        
        # Choose visualization type based on options
        if options.visualization_type == 'radar':
            self._draw_radar_chart(ax, themes, chapters, options)
        elif options.visualization_type == 'heatmap':
            self._draw_heatmap(ax, themes, chapters, options)
        elif options.visualization_type == 'bar':
            self._draw_bar_chart(ax, themes, chapters, options)
        else:
            # Default to radar chart
            self._draw_radar_chart(ax, themes, chapters, options)
        
        # Adjust layout
        plt.tight_layout()
        
        return fig    

    def save(self, path: str, options: Optional[ThemeAnalysisOptions] = None) -> ImageVisualizationResult:
        """
        Save the theme analysis visualization to a file.
        
        Args:
            path: Path to save the visualization
            options: Options for the visualization
            
        Returns:
            An ImageVisualizationResult object
        """
        # Get options
        if options is None:
            options = ThemeAnalysisOptions()
        
        # Ensure directory exists
        self._ensure_directory_exists(path)
        
        # Render the visualization
        fig = self.render(options)
        
        # Save the figure
        try:
            fig.savefig(path, dpi=options.dpi, format=options.output_format)
            plt.close(fig)
            
            # Get data for metadata
            data = self.data_provider.get_data()
            
            # Create result
            result = ImageVisualizationResult(
                file_path=path,
                format=options.output_format,
                visualization_type='theme_analysis',
                metadata={
                    'novel_id': self.data_provider.novel_id,
                    'theme_count': len(data.get('themes', [])),
                    'chapter_count': len(data.get('chapters', [])),
                    'visualization_type': options.visualization_type,
                    'options': options.to_dict()
                },
                title="Theme Analysis",
                description=f"Visualization of themes using {options.visualization_type} chart",
                width=options.width,
                height=options.height,
                dpi=options.dpi
            )
            
            return result
        except Exception as e:
            raise VisualizationError(f"Failed to save theme analysis visualization: {e}")
    
    def _draw_radar_chart(self, ax, themes: List[Dict], chapters: List[Dict], options: ThemeAnalysisOptions):
        """
        Draw a radar chart for theme analysis.
        
        Args:
            ax: The matplotlib Axes object
            themes: The themes data
            chapters: The chapters data
            options: The visualization options
        """
        # Clear the axes and create a polar projection
        ax.clear()
        ax = plt.subplot(111, polar=True)
        
        # Get theme names and overall strengths
        theme_names = [theme['name'] for theme in themes]
        theme_strengths = [theme['overall_strength'] for theme in themes]
        
        # Calculate angles for each theme
        num_themes = len(themes)
        angles = np.linspace(0, 2*np.pi, num_themes, endpoint=False).tolist()
        
        # Close the polygon
        theme_strengths.append(theme_strengths[0])
        angles.append(angles[0])
        
        # Draw the radar chart
        ax.plot(angles, theme_strengths, 'o-', linewidth=2)
        ax.fill(angles, theme_strengths, alpha=0.25)
        
        # Set the angle ticks
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(theme_names)
        
        # Set y-ticks
        ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
        ax.set_yticklabels(['0.2', '0.4', '0.6', '0.8', '1.0'])
        
        # Add a title
        ax.set_title("Theme Strength", fontsize=12)
        
        # Add theme descriptions as annotations
        for i, theme in enumerate(themes):
            angle = angles[i]
            strength = theme_strengths[i]
            description = theme.get('description', '')
            
            if description and options.show_intensity:
                # Calculate position for annotation
                x = 1.2 * strength * np.cos(angle)
                y = 1.2 * strength * np.sin(angle)
                
                # Add annotation
                ax.annotate(
                    description[:30] + ('...' if len(description) > 30 else ''),
                    (x, y),
                    textcoords='offset points',
                    xytext=(0, 10),
                    ha='center',
                    fontsize=8,
                    alpha=0.7,
                    bbox=dict(boxstyle='round,pad=0.3', fc='white', alpha=0.7)
                )
    
    def _draw_heatmap(self, ax, themes: List[Dict], chapters: List[Dict], options: ThemeAnalysisOptions):
        """
        Draw a heatmap for theme analysis.
        
        Args:
            ax: The matplotlib Axes object
            themes: The themes data
            chapters: The chapters data
            options: The visualization options
        """
        # Clear the axes
        ax.clear()
        
        # Create data for heatmap
        theme_names = [theme['name'] for theme in themes]
        chapter_numbers = [f"Ch {ch['number']}" for ch in chapters]
        
        # Create a matrix of theme presence in each chapter
        data = np.zeros((len(themes), len(chapters)))
        
        for i, theme in enumerate(themes):
            for j, chapter_presence in enumerate(theme['chapter_presence']):
                data[i, j] = chapter_presence['strength']
        
        # Create heatmap
        im = ax.imshow(data, cmap='YlOrRd')
        
        # Set ticks and labels
        ax.set_xticks(np.arange(len(chapters)))
        ax.set_yticks(np.arange(len(themes)))
        ax.set_xticklabels(chapter_numbers)
        ax.set_yticklabels(theme_names)
        
        # Rotate x-tick labels
        plt.setp(ax.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor")
        
        # Add colorbar
        cbar = ax.figure.colorbar(im, ax=ax)
        cbar.ax.set_ylabel("Theme Strength", rotation=-90, va="bottom")
        
        # Add title
        ax.set_title("Theme Presence by Chapter", fontsize=12)
        
        # Add text annotations if requested
        if options.show_intensity:
            for i in range(len(themes)):
                for j in range(len(chapters)):
                    text = ax.text(j, i, f"{data[i, j]:.2f}",
                                  ha="center", va="center", color="black" if data[i, j] < 0.7 else "white",
                                  fontsize=8)
    
    def _draw_bar_chart(self, ax, themes: List[Dict], chapters: List[Dict], options: ThemeAnalysisOptions):
        """
        Draw a bar chart for theme analysis.
        
        Args:
            ax: The matplotlib Axes object
            themes: The themes data
            chapters: The chapters data
            options: The visualization options
        """
        # Clear the axes
        ax.clear()
        
        # Get theme names and overall strengths
        theme_names = [theme['name'] for theme in themes]
        theme_strengths = [theme['overall_strength'] for theme in themes]
        
        # Create bar chart
        bars = ax.bar(theme_names, theme_strengths, color='skyblue')
        
        # Add labels and title
        ax.set_xlabel('Themes')
        ax.set_ylabel('Strength')
        ax.set_title('Overall Theme Strength', fontsize=12)
        
        # Rotate x-tick labels if there are many themes
        if len(themes) > 5:
            plt.setp(ax.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor")
        
        # Add value labels on top of bars
        if options.show_intensity:
            for bar in bars:
                height = bar.get_height()
                ax.annotate(f'{height:.2f}',
                           xy=(bar.get_x() + bar.get_width() / 2, height),
                           xytext=(0, 3),  # 3 points vertical offset
                           textcoords="offset points",
                           ha='center', va='bottom',
                           fontsize=8)
        
        # Set y-axis limit
        ax.set_ylim(0, 1.1)
        
        # Add grid
        ax.grid(True, linestyle='--', alpha=0.7, axis='y') 
   
    def add_custom_theme(self, theme_name: str, theme_description: str, keywords: List[str], importance: float = 5.0) -> bool:
        """
        Add a custom theme definition.
        
        Args:
            theme_name: The name of the theme
            theme_description: A description of the theme
            keywords: A list of keywords associated with the theme
            importance: The importance of the theme (0-10)
            
        Returns:
            True if the theme was added successfully, False otherwise
        """
        try:
            # Create a theme definition
            theme_def = {
                'name': theme_name,
                'description': theme_description,
                'keywords': keywords,
                'importance': importance
            }
            
            # Get the current custom themes
            custom_themes = self._get_custom_themes()
            
            # Add the new theme
            custom_themes.append(theme_def)
            
            # Save the custom themes
            self._save_custom_themes(custom_themes)
            
            return True
        except Exception as e:
            logger.error(f"Failed to add custom theme: {e}")
            return False
    
    def remove_custom_theme(self, theme_name: str) -> bool:
        """
        Remove a custom theme definition.
        
        Args:
            theme_name: The name of the theme to remove
            
        Returns:
            True if the theme was removed successfully, False otherwise
        """
        try:
            # Get the current custom themes
            custom_themes = self._get_custom_themes()
            
            # Filter out the theme to remove
            custom_themes = [t for t in custom_themes if t['name'] != theme_name]
            
            # Save the custom themes
            self._save_custom_themes(custom_themes)
            
            return True
        except Exception as e:
            logger.error(f"Failed to remove custom theme: {e}")
            return False
    
    def get_custom_themes(self) -> List[Dict[str, Any]]:
        """
        Get the list of custom theme definitions.
        
        Returns:
            A list of custom theme definitions
        """
        return self._get_custom_themes()
    
    def _get_custom_themes(self) -> List[Dict[str, Any]]:
        """
        Get the list of custom theme definitions from storage.
        
        Returns:
            A list of custom theme definitions
        """
        try:
            # Define the path to the custom themes file
            themes_dir = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'data', 'themes')
            os.makedirs(themes_dir, exist_ok=True)
            themes_file = os.path.join(themes_dir, f'custom_themes_{self.data_provider.novel_id}.json')
            
            # Check if the file exists
            if not os.path.exists(themes_file):
                return []
            
            # Read the file
            with open(themes_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to get custom themes: {e}")
            return []
    
    def _save_custom_themes(self, themes: List[Dict[str, Any]]) -> bool:
        """
        Save the list of custom theme definitions to storage.
        
        Args:
            themes: A list of custom theme definitions
            
        Returns:
            True if the themes were saved successfully, False otherwise
        """
        try:
            # Define the path to the custom themes file
            themes_dir = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'data', 'themes')
            os.makedirs(themes_dir, exist_ok=True)
            themes_file = os.path.join(themes_dir, f'custom_themes_{self.data_provider.novel_id}.json')
            
            # Write the file
            with open(themes_file, 'w') as f:
                json.dump(themes, f, indent=2)
            
            return True
        except Exception as e:
            logger.error(f"Failed to save custom themes: {e}")
            return False
    
    def detect_themes(self, text: str) -> List[Dict[str, Any]]:
        """
        Detect themes in a text.
        
        Args:
            text: The text to analyze
            
        Returns:
            A list of detected themes with their strengths
        """
        try:
            # Get custom themes
            custom_themes = self._get_custom_themes()
            
            # Detect themes
            detected_themes = []
            
            for theme in custom_themes:
                # Calculate theme strength based on keyword matches
                keywords = theme.get('keywords', [])
                if not keywords:
                    continue
                
                # Count keyword occurrences
                keyword_count = 0
                for keyword in keywords:
                    keyword_count += text.lower().count(keyword.lower())
                
                # Calculate strength (normalized to 0-1)
                strength = min(1.0, keyword_count / (len(text.split()) / 100))
                
                # Add to detected themes if strength is above threshold
                if strength > 0.1:
                    detected_themes.append({
                        'name': theme['name'],
                        'description': theme.get('description', ''),
                        'strength': strength
                    })
            
            # Sort by strength
            detected_themes.sort(key=lambda x: x['strength'], reverse=True)
            
            return detected_themes
        except Exception as e:
            logger.error(f"Failed to detect themes: {e}")
            return []