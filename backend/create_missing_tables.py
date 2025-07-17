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

def create_missing_tables():
    """Create missing tables in the database."""
    print("Checking for missing tables...")
    
    # Get the inspector
    inspector = inspect(engine)
    
    # Get existing tables
    existing_tables = inspector.get_table_names()
    print(f"Existing tables: {existing_tables}")
    
    # Check if the tables exist
    characters_exists = 'characters' in existing_tables
    relationships_exists = 'relationships' in existing_tables
    
    # Create the tables if they don't exist
    if not characters_exists:
        print("Creating characters table...")
        Character.__table__.create(engine)
        print("Characters table created.")
    else:
        print("Characters table already exists.")
    
    if not relationships_exists:
        print("Creating relationships table...")
        Relationship.__table__.create(engine)
        print("Relationships table created.")
    else:
        print("Relationships table already exists.")
    
    print("Database schema update complete.")

if __name__ == "__main__":
    create_missing_tables()