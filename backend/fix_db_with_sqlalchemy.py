#!/usr/bin/env python3
"""
Script to fix database schema using SQLAlchemy.
"""

import sys
import os

# Add the backend directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.db.session import engine
from app.db.models.novel import Base
from sqlalchemy import text

def fix_database_schema():
    """Fix the database schema by adding missing columns."""
    
    try:
        # Check if the order column exists in volumes table
        with engine.connect() as conn:
            # Check current schema
            result = conn.execute(text("PRAGMA table_info(volumes)"))
            columns = [row[1] for row in result.fetchall()]
            
            print(f"Current columns in volumes table: {columns}")
            
            # Add order column if it doesn't exist
            if 'order' not in columns:
                print("Adding 'order' column to volumes table...")
                conn.execute(text("ALTER TABLE volumes ADD COLUMN 'order' INTEGER"))
                print("Successfully added 'order' column to volumes table")
            else:
                print("'order' column already exists in volumes table")
            
            # Add blueprint column if it doesn't exist
            if 'blueprint' not in columns:
                print("Adding 'blueprint' column to volumes table...")
                conn.execute(text("ALTER TABLE volumes ADD COLUMN 'blueprint' TEXT"))
                print("Successfully added 'blueprint' column to volumes table")
            else:
                print("'blueprint' column already exists in volumes table")
            
            # Commit the changes
            conn.commit()
            print("Database schema updated successfully!")
            
    except Exception as e:
        print(f"Error updating database schema: {e}")
        raise

if __name__ == "__main__":
    fix_database_schema() 