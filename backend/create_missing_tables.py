#!/usr/bin/env python3
"""
Script to create missing tables in the database.
"""
import os
import sys
from sqlalchemy import inspect

# Add the parent directory to the path so we can import the app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import engine, Base
from app.models.character import Character
from app.models.relationship import Relationship
from app.models.event import Event
from app.models.world_state import WorldState
from app.models.location import Location, LocationConnection
from app.models.character_development import CharacterDevelopment
from app.models.theme import Theme, ThemePresence

def create_missing_tables():
    """Create missing tables in the database."""
    print("Checking for missing tables...")
    
    # Get the inspector
    inspector = inspect(engine)
    
    # Get existing tables
    existing_tables = inspector.get_table_names()
    print(f"Existing tables: {existing_tables}")
    
    # Define all tables and their corresponding models
    tables_to_check = [
        ('characters', Character, 'Characters'),
        ('relationships', Relationship, 'Relationships'),
        ('events', Event, 'Events'),
        ('world_states', WorldState, 'World States'),
        ('locations', Location, 'Locations'),
        ('location_connections', LocationConnection, 'Location Connections'),
        ('character_developments', CharacterDevelopment, 'Character Developments'),
        ('themes', Theme, 'Themes'),
        ('theme_presences', ThemePresence, 'Theme Presences'),
    ]
    
    # Check and create each table
    for table_name, model_class, display_name in tables_to_check:
        if table_name not in existing_tables:
            print(f"Creating {display_name.lower()} table...")
            try:
                model_class.__table__.create(engine)
                print(f"{display_name} table created.")
            except Exception as e:
                print(f"Error creating {display_name.lower()} table: {e}")
        else:
            print(f"{display_name} table already exists.")
    
    print("Database schema update complete.")

if __name__ == "__main__":
    create_missing_tables()