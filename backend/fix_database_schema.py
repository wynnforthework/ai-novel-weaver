#!/usr/bin/env python3
"""
Script to fix the database schema by adding missing columns.
"""

import sqlite3
import os

def fix_database_schema():
    """Add missing columns to the database."""
    
    # Get the database path
    db_path = "novel_database.db"
    
    if not os.path.exists(db_path):
        print(f"Database file {db_path} not found!")
        return
    
    print(f"Connecting to database: {db_path}")
    
    try:
        # Connect to the database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if the order column exists in volumes table
        cursor.execute("PRAGMA table_info(volumes)")
        columns = [column[1] for column in cursor.fetchall()]
        
        print(f"Current columns in volumes table: {columns}")
        
        # Add order column if it doesn't exist
        if 'order' not in columns:
            print("Adding 'order' column to volumes table...")
            cursor.execute("ALTER TABLE volumes ADD COLUMN 'order' INTEGER")
            print("Successfully added 'order' column to volumes table")
        else:
            print("'order' column already exists in volumes table")
        
        # Check if the blueprint column exists in volumes table
        if 'blueprint' not in columns:
            print("Adding 'blueprint' column to volumes table...")
            cursor.execute("ALTER TABLE volumes ADD COLUMN 'blueprint' TEXT")
            print("Successfully added 'blueprint' column to volumes table")
        else:
            print("'blueprint' column already exists in volumes table")
        
        # Commit the changes
        conn.commit()
        print("Database schema updated successfully!")
        
    except Exception as e:
        print(f"Error updating database schema: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    fix_database_schema() 