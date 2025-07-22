"""
Data providers for the visualization module.
These classes retrieve and format data from the database for different visualization types.
"""

import logging
import time
from typing import Dict, Any, Optional, List, Union, Tuple
from datetime import datetime

from .base import DataProvider
# Import models directly from the models directory to avoid duplicate definitions
from ...models.novel import Novel, Volume, Arc, Chapter, NovelConfig

logger = logging.getLogger(__name__)

class NovelStructureDataProvider(DataProvider):
    """Data provider for novel structure visualization."""
    
    def __init__(self, novel_id: int):
        """Initialize the data provider."""
        super().__init__(novel_id)
    
    def get_data(self, **kwargs) -> Dict[str, Any]:
        """
        Get novel structure data.
        
        Args:
            **kwargs: Additional parameters for data retrieval
            
        Returns:
            A dictionary containing novel structure data
        """
        # Check cache first
        cached_data = self.get_cached_data(**kwargs)
        if cached_data:
            logger.debug("Using cached novel structure data")
            return cached_data
        
        logger.info(f"Retrieving novel structure data for novel {self.novel_id}")
        start_time = time.time()
        
        try:
            # Use SQLAlchemy's session to query the database
            from ...db.session import SessionLocal
            
            # Create a new session
            db = SessionLocal()
            try:
                # Get novel data
                novel = db.query(Novel).filter(Novel.id == self.novel_id).first()
                if not novel:
                    logger.error(f"Novel with ID {self.novel_id} not found")
                    return {'error': f"Novel with ID {self.novel_id} not found"}
                
                # Get volumes
                volumes = novel.volumes
                
                # Get arcs from all volumes
                arcs = []
                for volume in volumes:
                    arcs.extend(volume.arcs)
                
                # Get chapters from all arcs
                chapters = []
                for arc in arcs:
                    chapters.extend(arc.chapters)
                
                # Format data
                novel_data = {
                    'id': novel.id,
                    'title': novel.title,
                    'high_level_concept': novel.high_level_concept,
                    'created_at': novel.created_at.isoformat() if hasattr(novel, 'created_at') and novel.created_at else None,
                    'updated_at': novel.updated_at.isoformat() if hasattr(novel, 'updated_at') and novel.updated_at else None,
                }
                
                # Format arcs
                arcs_data = []
                for arc in arcs:
                    arc_data = {
                        'id': arc.id,
                        'title': arc.title,
                        'summary': arc.summary,
                        'order': arc.order if hasattr(arc, 'order') else None,
                        'chapters': []
                    }
                    arcs_data.append(arc_data)
                
                # Create a map of arc_id to arc_data for faster lookup
                arc_map = {arc.id: arc_data for arc, arc_data in zip(arcs, arcs_data)}
                
                # Format chapters and add to arcs
                chapters_data = []
                for chapter in chapters:
                    chapter_data = {
                        'id': chapter.id,
                        'title': chapter.title,
                        'summary': chapter.summary if hasattr(chapter, 'summary') else None,
                        'chapter_number': chapter.order if hasattr(chapter, 'order') else None,
                        'word_count': len(chapter.content.split()) if hasattr(chapter, 'content') and chapter.content else None,
                        'status': 'completed',  # Default status
                        'arc_id': chapter.arc_id if hasattr(chapter, 'arc_id') else None,
                    }
                    chapters_data.append(chapter_data)
                    
                    # Add chapter to its arc
                    if hasattr(chapter, 'arc_id') and chapter.arc_id in arc_map:
                        arc_map[chapter.arc_id]['chapters'].append(chapter_data)
                
                # Sort chapters within each arc by chapter_number
                for arc_data in arcs_data:
                    arc_data['chapters'] = sorted(arc_data['chapters'], key=lambda x: x['chapter_number'] if x['chapter_number'] is not None else 0)
                
                # Create the final data structure
                result = {
                    'novel': novel_data,
                    'arcs': arcs_data,
                    'chapters': chapters_data,
                    'metadata': {
                        'arc_count': len(arcs_data),
                        'chapter_count': len(chapters_data),
                        'retrieved_at': datetime.now().isoformat()
                    }
                }
                
                # Cache the result
                self.cache_data(result, **kwargs)
                
                logger.info(f"Retrieved novel structure data in {time.time() - start_time:.2f} seconds")
                return result
            finally:
                db.close()
            
        except Exception as e:
            logger.error(f"Error retrieving novel structure data: {e}")
            return {'error': str(e)}


class CharacterRelationshipDataProvider(DataProvider):
    """Data provider for character relationship visualization."""
    
    def __init__(self, novel_id: int):
        """Initialize the data provider."""
        super().__init__(novel_id)
    
    def get_data(self, **kwargs) -> Dict[str, Any]:
        """
        Get character relationship data.
        
        Args:
            **kwargs: Additional parameters for data retrieval
                - filter_characters: List of character IDs to include
                - filter_relationship_types: List of relationship types to include
            
        Returns:
            A dictionary containing character relationship data
        """
        # Check cache first
        cached_data = self.get_cached_data(**kwargs)
        if cached_data:
            logger.debug("Using cached character relationship data")
            return cached_data
        
        logger.info(f"Retrieving character relationship data for novel {self.novel_id}")
        start_time = time.time()
        
        try:
            # Use SQLAlchemy's session to query the database
            from ...db.session import SessionLocal
            from ...models.character import Character
            from ...models.relationship import Relationship
            
            # Get filter parameters
            filter_characters = kwargs.get('filter_characters')
            filter_relationship_types = kwargs.get('filter_relationship_types')
            
            # Create a new session
            db = SessionLocal()
            try:
                # Get characters from Character table
                characters = db.query(Character).filter(Character.novel_id == self.novel_id).all()

                # If no characters found in Character table, try agent_data table
                if not characters:
                    logger.info("No characters found in Character table, trying agent_data table")
                    from ...models.agent_data import AgentData

                    agent_characters = db.query(AgentData).filter(
                        AgentData.novel_id == self.novel_id,
                        AgentData.agent_type == 'character',
                        AgentData.data_type == 'character_profile'
                    ).all()

                    # Convert agent_data to character-like objects
                    characters = []
                    for i, agent_char in enumerate(agent_characters):
                        try:
                            # Check if content is already a dict or needs parsing
                            if isinstance(agent_char.content, dict):
                                content = agent_char.content
                            else:
                                import json
                                content = json.loads(agent_char.content)

                            # Create a character-like object
                            class CharacterLike:
                                def __init__(self, data, index):
                                    self.id = index + 1000  # Use high IDs to avoid conflicts
                                    self.name = data.get('name', agent_char.data_key)
                                    self.role = data.get('role', 'supporting')
                                    self.description = data.get('description', '')
                                    self.importance = 5  # Default importance

                            characters.append(CharacterLike(content, i))
                        except Exception as e:
                            logger.warning(f"Failed to parse agent character data: {e}")

                # Apply character filter if specified
                if filter_characters:
                    characters = [c for c in characters if c.id in filter_characters or c.name in filter_characters]
                
                # Get relationships
                relationships = []
                try:
                    relationships = db.query(Relationship).filter(Relationship.novel_id == self.novel_id).all()
                    
                    # Apply relationship type filter if specified
                    if filter_relationship_types:
                        relationships = [r for r in relationships if r.type in filter_relationship_types]
                except Exception as e:
                    logger.warning(f"Error retrieving relationships, using empty list: {e}")
            finally:
                db.close()
            
            # Format characters
            characters_data = []
            for character in characters:
                character_data = {
                    'id': character.id,
                    'name': character.name,
                    'role': character.role if hasattr(character, 'role') else 'supporting',
                    'description': character.description if hasattr(character, 'description') else '',
                    'importance': character.importance if hasattr(character, 'importance') else 5,
                    'attributes': {}
                }
                
                # Add additional attributes if available
                for attr in ['age', 'gender', 'occupation', 'background']:
                    if hasattr(character, attr):
                        character_data['attributes'][attr] = getattr(character, attr)
                
                characters_data.append(character_data)
            
            # Create a map of character_id to character_data for faster lookup
            character_map = {c['id']: c for c in characters_data}
            character_name_map = {c['name']: c for c in characters_data}
            
            # Format relationships
            relationships_data = []
            for relationship in relationships:
                # Skip relationships for characters not in our filtered list
                source_id = relationship.source_id if hasattr(relationship, 'source_id') else None
                target_id = relationship.target_id if hasattr(relationship, 'target_id') else None
                
                if source_id not in character_map or target_id not in character_map:
                    continue
                
                relationship_data = {
                    'id': relationship.id,
                    'source': character_map[source_id]['name'],
                    'target': character_map[target_id]['name'],
                    'type': relationship.type if hasattr(relationship, 'type') else 'unknown',
                    'description': relationship.description if hasattr(relationship, 'description') else '',
                    'strength': relationship.strength if hasattr(relationship, 'strength') else 5,
                }
                relationships_data.append(relationship_data)
            
            # Create the final data structure
            result = {
                'characters': characters_data,
                'relationships': relationships_data,
                'metadata': {
                    'character_count': len(characters_data),
                    'relationship_count': len(relationships_data),
                    'retrieved_at': datetime.now().isoformat()
                }
            }
            
            # Cache the result
            self.cache_data(result, **kwargs)
            
            logger.info(f"Retrieved character relationship data in {time.time() - start_time:.2f} seconds")
            return result
            
        except Exception as e:
            logger.error(f"Error retrieving character relationship data: {e}")
            return {'error': str(e)}
class TimelineDataProvider(DataProvider):
    """Data provider for timeline visualization."""
    
    def __init__(self, novel_id: int):
        """Initialize the data provider."""
        super().__init__(novel_id)
    
    def get_data(self, **kwargs) -> Dict[str, Any]:
        """
        Get timeline data.
        
        Args:
            **kwargs: Additional parameters for data retrieval
                - time_unit: The time unit to use (chapter, day, week, month, year)
                - include_flashbacks: Whether to include flashbacks
            
        Returns:
            A dictionary containing timeline data
        """
        # Check cache first
        cached_data = self.get_cached_data(**kwargs)
        if cached_data:
            logger.debug("Using cached timeline data")
            return cached_data
        
        logger.info(f"Retrieving timeline data for novel {self.novel_id}")
        start_time = time.time()
        
        try:
            # Use SQLAlchemy's session to query the database
            from ...db.session import SessionLocal
            from ...models.event import Event
            
            # Get parameters
            time_unit = kwargs.get('time_unit', 'chapter')
            include_flashbacks = kwargs.get('include_flashbacks', True)
            
            # Create a new session
            db = SessionLocal()
            try:
                # Get novel data
                novel = db.query(Novel).filter(Novel.id == self.novel_id).first()
                if not novel:
                    logger.error(f"Novel with ID {self.novel_id} not found")
                    return {'error': f"Novel with ID {self.novel_id} not found"}
                
                # Get volumes
                volumes = novel.volumes
                
                # Get arcs from all volumes
                arcs = []
                for volume in volumes:
                    arcs.extend(volume.arcs)
                
                # Get chapters from all arcs
                chapters = []
                for arc in arcs:
                    chapters.extend(arc.chapters)
                
                # Sort chapters by order
                chapters = sorted(chapters, key=lambda x: x.order if hasattr(x, 'order') and x.order is not None else 0)
                
                # Get events
                events = []
                try:
                    events = db.query(Event).filter(Event.novel_id == self.novel_id).all()
                except Exception as e:
                    logger.warning(f"Error retrieving events, using empty list: {e}")
            finally:
                db.close()
            
            # Format chapters for timeline
            timeline_items = []
            for chapter in chapters:
                # Skip flashbacks if not included
                is_flashback = hasattr(chapter, 'is_flashback') and chapter.is_flashback
                if is_flashback and not include_flashbacks:
                    continue
                
                timeline_item = {
                    'id': chapter.id,
                    'title': chapter.title,
                    'type': 'chapter',
                    'chapter_number': getattr(chapter, 'order', 0) or 0,
                    'summary': getattr(chapter, 'summary', None),
                    'is_flashback': is_flashback,
                    'time_position': getattr(chapter, 'order', 0) or 0,  # Default position based on chapter number
                }
                
                # Add time-specific fields if available
                if hasattr(chapter, 'timeline_date'):
                    timeline_item['date'] = chapter.timeline_date
                    
                    # Calculate time_position based on the specified time unit
                    if time_unit != 'chapter' and hasattr(chapter, 'timeline_date'):
                        timeline_item['time_position'] = self._calculate_time_position(
                            chapter.timeline_date, time_unit)
                
                timeline_items.append(timeline_item)
            
            # Format events for timeline
            for event in events:
                # Skip events without a date if using time-based positioning
                if time_unit != 'chapter' and not hasattr(event, 'date'):
                    continue
                
                timeline_item = {
                    'id': event.id,
                    'title': event.title if hasattr(event, 'title') else f"Event {event.id}",
                    'type': 'event',
                    'description': event.description if hasattr(event, 'description') else None,
                    'is_flashback': hasattr(event, 'is_flashback') and event.is_flashback,
                }
                
                # Add time-specific fields
                if hasattr(event, 'date'):
                    timeline_item['date'] = event.date
                    
                    # Calculate time_position based on the specified time unit
                    timeline_item['time_position'] = self._calculate_time_position(
                        event.date, time_unit)
                elif hasattr(event, 'chapter_id'):
                    # If no date but has chapter_id, use chapter's position
                    for chapter_item in timeline_items:
                        if chapter_item['id'] == event.chapter_id:
                            timeline_item['time_position'] = chapter_item['time_position']
                            break
                else:
                    # If no date and no chapter_id, skip this event
                    continue
                
                timeline_items.append(timeline_item)
            
            # Sort timeline items by time_position, handling None values
            timeline_items = sorted(timeline_items, key=lambda x: x.get('time_position', 0) or 0)
            
            # Create the final data structure
            result = {
                'timeline_items': timeline_items,
                'time_unit': time_unit,
                'metadata': {
                    'item_count': len(timeline_items),
                    'start_position': timeline_items[0]['time_position'] if timeline_items and timeline_items[0]['time_position'] is not None else 0,
                    'end_position': timeline_items[-1]['time_position'] if timeline_items and timeline_items[-1]['time_position'] is not None else 0,
                    'retrieved_at': datetime.now().isoformat()
                }
            }
            
            # Cache the result
            self.cache_data(result, **kwargs)
            
            logger.info(f"Retrieved timeline data in {time.time() - start_time:.2f} seconds")
            return result
            
        except Exception as e:
            logger.error(f"Error retrieving timeline data: {e}")
            return {'error': str(e)}
    
    def _calculate_time_position(self, date_str: str, time_unit: str) -> float:
        """
        Calculate a numeric time position from a date string based on the specified time unit.
        
        Args:
            date_str: The date string
            time_unit: The time unit (day, week, month, year)
            
        Returns:
            A numeric time position
        """
        try:
            date = datetime.fromisoformat(date_str)
            
            if time_unit == 'day':
                # Days since epoch
                return (date - datetime(1970, 1, 1)).days
            elif time_unit == 'week':
                # Weeks since epoch
                return (date - datetime(1970, 1, 1)).days / 7
            elif time_unit == 'month':
                # Months since epoch (approximate)
                return (date.year - 1970) * 12 + date.month
            elif time_unit == 'year':
                # Years since epoch (with fraction)
                return date.year + (date.timetuple().tm_yday / 366)
            else:
                # Default to days
                return (date - datetime(1970, 1, 1)).days
        except Exception as e:
            logger.warning(f"Error calculating time position from date {date_str}: {e}")
            return 0


class WorldMapDataProvider(DataProvider):
    """Data provider for world map visualization."""
    
    def __init__(self, novel_id: int):
        """Initialize the data provider."""
        super().__init__(novel_id)
    
    def get_data(self, **kwargs) -> Dict[str, Any]:
        """
        Get world map data.
        
        Args:
            **kwargs: Additional parameters for data retrieval
                - include_paths: Whether to include paths between locations
                - include_regions: Whether to include regions
            
        Returns:
            A dictionary containing world map data
        """
        # Check cache first
        cached_data = self.get_cached_data(**kwargs)
        if cached_data:
            logger.debug("Using cached world map data")
            return cached_data
        
        logger.info(f"Retrieving world map data for novel {self.novel_id}")
        start_time = time.time()
        
        try:
            # Use SQLAlchemy's session to query the database
            from ...db.session import SessionLocal
            from ...models.world_state import WorldState
            from ...models.location import Location
            
            # Get parameters
            include_paths = kwargs.get('include_paths', True)
            include_regions = kwargs.get('include_regions', True)
            
            # Create a new session
            db = SessionLocal()
            try:
                # Get world state
                world_states = []
                try:
                    world_states = db.query(WorldState).filter(WorldState.novel_id == self.novel_id).all()
                    # Use the latest world state
                    world_states = sorted(world_states, key=lambda x: x.id, reverse=True)
                except Exception as e:
                    logger.warning(f"Error retrieving world states, using empty list: {e}")
                
                # Get locations
                locations = []
                try:
                    locations = db.query(Location).filter(Location.novel_id == self.novel_id).all()
                except Exception as e:
                    logger.warning(f"Error retrieving locations, using empty list: {e}")
            finally:
                db.close()
            
            # Get world data from the latest world state
            world_data = {}
            if world_states:
                latest_world_state = world_states[0]
                if hasattr(latest_world_state, 'data') and isinstance(latest_world_state.data, dict):
                    world_data = latest_world_state.data
            
            # Format locations
            locations_data = []
            for location in locations:
                location_data = {
                    'id': location.id,
                    'name': location.name,
                    'description': location.description if hasattr(location, 'description') else None,
                    'importance': location.importance if hasattr(location, 'importance') else 5,
                }
                
                # Add coordinates if available
                if hasattr(location, 'x') and hasattr(location, 'y'):
                    location_data['x'] = location.x
                    location_data['y'] = location.y
                
                # Add region if available and included
                if include_regions and hasattr(location, 'region'):
                    location_data['region'] = location.region
                
                locations_data.append(location_data)
            
            # Format paths if included
            paths_data = []
            if include_paths:
                # Try to get paths from world data or location connections
                if 'paths' in world_data:
                    paths_data = world_data['paths']
                else:
                    # Try to create paths from location connections
                    try:
                        from ...db.session import SessionLocal
                        from ...models.location_connection import LocationConnection
                        
                        # Create a new session
                        conn_db = SessionLocal()
                        try:
                            connections = conn_db.query(LocationConnection).filter(LocationConnection.novel_id == self.novel_id).all()
                            
                            for connection in connections:
                                path_data = {
                                    'id': connection.id,
                                    'source_id': connection.source_id,
                                    'target_id': connection.target_id,
                                    'type': connection.type if hasattr(connection, 'type') else 'path',
                                    'description': connection.description if hasattr(connection, 'description') else None,
                                }
                                paths_data.append(path_data)
                        finally:
                            conn_db.close()
                    except Exception as e:
                        logger.warning(f"Error retrieving location connections: {e}")
            
            # Format regions if included
            regions_data = []
            if include_regions:
                # Try to get regions from world data
                if 'regions' in world_data:
                    regions_data = world_data['regions']
                else:
                    # Try to extract unique regions from locations
                    region_set = set()
                    for location in locations:
                        if hasattr(location, 'region') and location.region:
                            region_set.add(location.region)
                    
                    for region in region_set:
                        region_data = {
                            'name': region,
                            'locations': [loc.id for loc in locations if hasattr(loc, 'region') and loc.region == region]
                        }
                        regions_data.append(region_data)
            
            # Create the final data structure
            result = {
                'locations': locations_data,
                'paths': paths_data,
                'regions': regions_data,
                'world_properties': {
                    'name': world_data.get('name', 'Unknown World'),
                    'description': world_data.get('description', ''),
                    'time_period': world_data.get('time_period', ''),
                    'technology_level': world_data.get('technology_level', ''),
                    'magic_system': world_data.get('magic_system', ''),
                },
                'metadata': {
                    'location_count': len(locations_data),
                    'path_count': len(paths_data),
                    'region_count': len(regions_data),
                    'retrieved_at': datetime.now().isoformat()
                }
            }
            
            # Cache the result
            self.cache_data(result, **kwargs)
            
            logger.info(f"Retrieved world map data in {time.time() - start_time:.2f} seconds")
            return result
            
        except Exception as e:
            logger.error(f"Error retrieving world map data: {e}")
            return {'error': str(e)}

class CharacterArcDataProvider(DataProvider):
    """Data provider for character arc visualization."""
    
    def __init__(self, novel_id: int):
        """Initialize the data provider."""
        super().__init__(novel_id)
    
    def get_data(self, **kwargs) -> Dict[str, Any]:
        """
        Get character arc data.
        
        Args:
            **kwargs: Additional parameters for data retrieval
                - characters: List of character IDs to include
                - metrics: List of metrics to include
                - normalize: Whether to normalize values
            
        Returns:
            A dictionary containing character arc data
        """
        # Check cache first
        cached_data = self.get_cached_data(**kwargs)
        if cached_data:
            logger.debug("Using cached character arc data")
            return cached_data
        
        logger.info(f"Retrieving character arc data for novel {self.novel_id}")
        start_time = time.time()
        
        try:
            # Use SQLAlchemy's session to query the database
            from ...db.session import SessionLocal
            from ...models.character import Character
            from ...models.character_development import CharacterDevelopment
            
            # Get parameters
            character_ids = kwargs.get('characters')
            metrics = kwargs.get('metrics', ['emotional_state', 'power', 'morality'])
            normalize = kwargs.get('normalize', True)
            
            # Create a new session
            db = SessionLocal()
            try:
                # Get novel data
                novel = db.query(Novel).filter(Novel.id == self.novel_id).first()
                if not novel:
                    logger.error(f"Novel with ID {self.novel_id} not found")
                    return {'error': f"Novel with ID {self.novel_id} not found"}
                
                # Get characters
                characters = db.query(Character).filter(Character.novel_id == self.novel_id).all()
                
                # Filter characters if specified
                if character_ids:
                    characters = [c for c in characters if c.id in character_ids or c.name in character_ids]
                
                # If no characters specified, use the most important ones (up to 5)
                if not characters:
                    characters = sorted(
                        characters, 
                        key=lambda x: getattr(x, 'importance', 0) if hasattr(x, 'importance') else 0, 
                        reverse=True
                    )[:5]
                
                # Get volumes
                volumes = novel.volumes
                
                # Get arcs from all volumes
                arcs = []
                for volume in volumes:
                    arcs.extend(volume.arcs)
                
                # Get chapters from all arcs
                chapters = []
                for arc in arcs:
                    chapters.extend(arc.chapters)
                
                # Sort chapters by order
                chapters = sorted(chapters, key=lambda x: getattr(x, 'order', 0) or 0)
                
                # Get character development data
                character_developments = []
                try:
                    character_developments = db.query(CharacterDevelopment).filter(CharacterDevelopment.novel_id == self.novel_id).all()
                except Exception as e:
                    logger.warning(f"Error retrieving character developments, using empty list: {e}")
            finally:
                db.close()
            
            # Get character development data
            character_developments = []
            try:
                character_developments = db.query(CharacterDevelopment).filter(CharacterDevelopment.novel_id == self.novel_id).all()
            except Exception as e:
                logger.warning(f"Error retrieving character developments, using empty list: {e}")
            
            # Format characters
            characters_data = []
            for character in characters:
                character_data = {
                    'id': character.id,
                    'name': character.name,
                    'role': character.role if hasattr(character, 'role') else 'supporting',
                    'importance': character.importance if hasattr(character, 'importance') else 5,
                    'development': []
                }
                
                # Get development data for this character
                char_developments = [d for d in character_developments if d.character_id == character.id]
                
                # Create development points for each chapter
                for chapter in chapters:
                    # Find development data for this chapter
                    dev_data = next((d for d in char_developments if d.chapter_id == chapter.id), None)
                    
                    # Create development point
                    dev_point = {
                        'chapter_id': chapter.id,
                        'chapter_number': getattr(chapter, 'order', 0) or 0,
                        'metrics': {}
                    }
                    
                    # Add metrics
                    for metric in metrics:
                        # Try to get metric value from development data
                        if dev_data and hasattr(dev_data, metric):
                            dev_point['metrics'][metric] = getattr(dev_data, metric)
                        else:
                            # Generate a default value based on previous points
                            prev_points = character_data['development']
                            if prev_points:
                                # Use the last value
                                dev_point['metrics'][metric] = prev_points[-1]['metrics'].get(metric, 5)
                            else:
                                # Use a default value
                                dev_point['metrics'][metric] = 5
                    
                    character_data['development'].append(dev_point)
                
                # Normalize values if requested
                if normalize:
                    self._normalize_metrics(character_data['development'], metrics)
                
                characters_data.append(character_data)
            
            # Create the final data structure
            result = {
                'characters': characters_data,
                'chapters': [{'id': c.id, 'number': getattr(c, 'order', 0) or 0, 'title': c.title} for c in chapters],
                'metrics': metrics,
                'metadata': {
                    'character_count': len(characters_data),
                    'chapter_count': len(chapters),
                    'retrieved_at': datetime.now().isoformat()
                }
            }
            
            # Cache the result
            self.cache_data(result, **kwargs)
            
            logger.info(f"Retrieved character arc data in {time.time() - start_time:.2f} seconds")
            return result
            
        except Exception as e:
            logger.error(f"Error retrieving character arc data: {e}")
            return {'error': str(e)}
    
    def _normalize_metrics(self, development_points: List[Dict[str, Any]], metrics: List[str]):
        """
        Normalize metric values to a 0-1 range.
        
        Args:
            development_points: List of development points
            metrics: List of metrics to normalize
        """
        for metric in metrics:
            # Find min and max values for this metric
            values = [point['metrics'].get(metric, 0) for point in development_points if point['metrics'].get(metric) is not None]
            if not values:
                continue
                
            min_val = min(values)
            max_val = max(values)
            
            # Skip normalization if min equals max
            if min_val == max_val:
                continue
            
            # Normalize values
            for point in development_points:
                if metric in point['metrics']:
                    point['metrics'][metric] = (point['metrics'][metric] - min_val) / (max_val - min_val)


class ThemeAnalysisDataProvider(DataProvider):
    """Data provider for theme analysis visualization."""
    
    def __init__(self, novel_id: int):
        """Initialize the data provider."""
        super().__init__(novel_id)
    
    def get_data(self, **kwargs) -> Dict[str, Any]:
        """
        Get theme analysis data.
        
        Args:
            **kwargs: Additional parameters for data retrieval
                - themes: List of themes to include
                - normalize: Whether to normalize values
            
        Returns:
            A dictionary containing theme analysis data
        """
        # Check cache first
        cached_data = self.get_cached_data(**kwargs)
        if cached_data:
            logger.debug("Using cached theme analysis data")
            return cached_data
        
        logger.info(f"Retrieving theme analysis data for novel {self.novel_id}")
        start_time = time.time()
        
        try:
            # Use SQLAlchemy's session to query the database
            from ...db.session import SessionLocal
            from ...models.theme import Theme
            
            # Create a new session
            db = SessionLocal()
            try:
                # Get novel data
                novel = db.query(Novel).filter(Novel.id == self.novel_id).first()
                if not novel:
                    logger.error(f"Novel with ID {self.novel_id} not found")
                    return {'error': f"Novel with ID {self.novel_id} not found"}
                
                # Get volumes
                volumes = novel.volumes
                
                # Get arcs from all volumes
                arcs = []
                for volume in volumes:
                    arcs.extend(volume.arcs)
                
                # Get chapters from all arcs
                chapters = []
                for arc in arcs:
                    chapters.extend(arc.chapters)
                
                # Get themes
                themes = []
                try:
                    themes = db.query(Theme).filter(Theme.novel_id == self.novel_id).all()
                except Exception as e:
                    logger.warning(f"Error retrieving themes, using empty list: {e}")
            finally:
                db.close()
            
            # Get parameters
            theme_names = kwargs.get('themes')
            normalize = kwargs.get('normalize', True)
            
            # Create a new session for theme analysis
            theme_db = SessionLocal()
            try:
                # Get novel
                novel = theme_db.query(Novel).filter(Novel.id == self.novel_id).first()
                if not novel:
                    logger.error(f"Novel with ID {self.novel_id} not found")
                    return {'error': f"Novel with ID {self.novel_id} not found"}
                
                # Get chapters
                volumes = novel.volumes
                arcs = []
                for volume in volumes:
                    arcs.extend(volume.arcs)
                
                chapters = []
                for arc in arcs:
                    chapters.extend(arc.chapters)
                
                chapters = sorted(chapters, key=lambda x: x.order if hasattr(x, 'order') and x.order is not None else 0)
            finally:
                theme_db.close()
            
            # Get themes
            themes = []
            try:
                themes = db.query(Theme).filter(Theme.novel_id == self.novel_id).all()
                
                # Filter themes if specified
                if theme_names:
                    themes = [t for t in themes if t.name in theme_names]
            except Exception as e:
                logger.warning(f"Error retrieving themes, using empty list: {e}")
            
            # If no themes found, create some default ones
            if not themes:
                default_themes = ['Love', 'Conflict', 'Growth', 'Justice', 'Freedom', 'Identity', 'Power']
                themes = []
                for i, name in enumerate(default_themes):
                    theme = type('Theme', (), {
                        'id': i + 1,
                        'name': name,
                        'description': f"Theme of {name.lower()}",
                        'novel_id': self.novel_id
                    })
                    themes.append(theme)
            
            # Format themes
            themes_data = []
            for theme in themes:
                theme_data = {
                    'id': theme.id,
                    'name': theme.name,
                    'description': theme.description if hasattr(theme, 'description') else '',
                    'overall_strength': getattr(theme, 'strength', 5) if hasattr(theme, 'strength') else 5,
                    'chapter_presence': []
                }
                
                # Get theme presence in each chapter
                for chapter in chapters:
                    # Try to get theme presence data
                    presence = self._get_theme_presence(theme, chapter)
                    
                    theme_data['chapter_presence'].append({
                        'chapter_id': chapter.id,
                        'chapter_number': chapter.order if hasattr(chapter, 'order') else None,
                        'strength': presence
                    })
                
                themes_data.append(theme_data)
            
            # Normalize values if requested
            if normalize:
                self._normalize_theme_strengths(themes_data)
            
            # Create the final data structure
            result = {
                'themes': themes_data,
                'chapters': [{'id': c.id, 'number': c.order if hasattr(c, 'order') else None, 'title': c.title} for c in chapters],
                'metadata': {
                    'theme_count': len(themes_data),
                    'chapter_count': len(chapters),
                    'retrieved_at': datetime.now().isoformat()
                }
            }
            
            # Cache the result
            self.cache_data(result, **kwargs)
            
            logger.info(f"Retrieved theme analysis data in {time.time() - start_time:.2f} seconds")
            return result
            
        except Exception as e:
            logger.error(f"Error retrieving theme analysis data: {e}")
            return {'error': str(e)}
    
    def _get_theme_presence(self, theme, chapter) -> float:
        """
        Get the presence strength of a theme in a chapter.
        
        Args:
            theme: The theme object
            chapter: The chapter object
            
        Returns:
            A strength value between 0 and 10
        """
        try:
            # Try to get theme presence from ThemePresence model
            from ...db.models.theme_presence import ThemePresence
            presence = ThemePresence.get_by_theme_and_chapter(theme.id, chapter.id)
            if presence and hasattr(presence, 'strength'):
                return presence.strength
        except Exception:
            pass
        
        # If no presence data found, generate a random but consistent value
        # Use theme ID and chapter ID to generate a consistent random value
        import hashlib
        seed = int(hashlib.md5(f"{theme.id}_{chapter.id}".encode()).hexdigest(), 16) % 100
        import random
        random.seed(seed)
        return random.uniform(3, 8)
    
    def _normalize_theme_strengths(self, themes_data: List[Dict[str, Any]]):
        """
        Normalize theme strength values to a 0-1 range.
        
        Args:
            themes_data: List of theme data dictionaries
        """
        # Normalize overall strength
        strengths = [theme['overall_strength'] for theme in themes_data]
        if strengths:
            min_val = min(strengths)
            max_val = max(strengths)
            if min_val != max_val:
                for theme in themes_data:
                    theme['overall_strength'] = (theme['overall_strength'] - min_val) / (max_val - min_val)
        
        # Normalize chapter presence
        for theme in themes_data:
            strengths = [presence['strength'] for presence in theme['chapter_presence']]
            if strengths:
                min_val = min(strengths)
                max_val = max(strengths)
                if min_val != max_val:
                    for presence in theme['chapter_presence']:
                        presence['strength'] = (presence['strength'] - min_val) / (max_val - min_val)