#!/usr/bin/env python3
"""
Script to check the current database schema.
"""

import sqlite3
import os

def check_database_schema():
    """Check the current database schema."""
    
    db_path = "novel_database.db"
    
    if not os.path.exists(db_path):
        print(f"Database file {db_path} not found!")
        return
    
    print(f"Checking database: {db_path}")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check volumes table structure
        cursor.execute("PRAGMA table_info(volumes)")
        columns = cursor.fetchall()
        
        print("\nVolumes table columns:")
        for column in columns:
            print(f"  {column[1]} ({column[2]}) - nullable: {column[3]}")
        
        # Check arcs table structure
        cursor.execute("PRAGMA table_info(arcs)")
        columns = cursor.fetchall()
        
        print("\nArcs table columns:")
        for column in columns:
            print(f"  {column[1]} ({column[2]}) - nullable: {column[3]}")
        
        # Check chapters table structure
        cursor.execute("PRAGMA table_info(chapters)")
        columns = cursor.fetchall()
        
        print("\nChapters table columns:")
        for column in columns:
            print(f"  {column[1]} ({column[2]}) - nullable: {column[3]}")
        
        # Check novels table structure
        cursor.execute("PRAGMA table_info(novels)")
        columns = cursor.fetchall()
        
        print("\nNovels table columns:")
        for column in columns:
            print(f"  {column[1]} ({column[2]}) - nullable: {column[3]}")
        
    except Exception as e:
        print(f"Error checking database schema: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    check_database_schema() 