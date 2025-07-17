"""
Script to add missing columns to the novels table.
"""

import os
import sqlite3
from datetime import datetime

# Build the path to the database file
backend_dir = os.path.abspath(os.path.dirname(__file__))
database_path = os.path.join(backend_dir, 'novel_database.db')

def add_missing_columns():
    """Add missing columns to the novels table."""
    print(f"Using database at: {database_path}")
    
    # Connect to the database
    conn = sqlite3.connect(database_path)
    cursor = conn.cursor()
    
    # Check if the columns already exist
    cursor.execute("PRAGMA table_info(novels)")
    columns = [column[1] for column in cursor.fetchall()]
    
    print(f"Existing columns: {columns}")
    
    # Add created_at column if it doesn't exist
    if 'created_at' not in columns:
        print("Adding created_at column...")
        cursor.execute("ALTER TABLE novels ADD COLUMN created_at TIMESTAMP")
        # Set default value for existing rows
        current_time = datetime.utcnow().isoformat()
        cursor.execute(f"UPDATE novels SET created_at = '{current_time}'")
    
    # Add updated_at column if it doesn't exist
    if 'updated_at' not in columns:
        print("Adding updated_at column...")
        cursor.execute("ALTER TABLE novels ADD COLUMN updated_at TIMESTAMP")
        # Set default value for existing rows
        current_time = datetime.utcnow().isoformat()
        cursor.execute(f"UPDATE novels SET updated_at = '{current_time}'")
    
    # Commit the changes
    conn.commit()
    
    # Verify the changes
    cursor.execute("PRAGMA table_info(novels)")
    columns = [column[1] for column in cursor.fetchall()]
    print(f"Updated columns: {columns}")
    
    # Close the connection
    conn.close()
    
    print("Database schema update completed.")

if __name__ == "__main__":
    add_missing_columns()