"""
Script to check the database schema against the models.
"""

import os
import sqlite3
from sqlalchemy import inspect
from sqlalchemy.orm import Session

from app.db.session import engine, Base
from app.models.novel import Novel, NovelConfig, Volume, Arc, Chapter

def check_database_schema():
    """Check the database schema against the models."""
    print("Checking database schema...")
    
    # Get the inspector
    inspector = inspect(engine)
    
    # Get all table names
    table_names = inspector.get_table_names()
    print(f"Tables in database: {table_names}")
    
    # Check each model's table
    models = [Novel, NovelConfig, Volume, Arc, Chapter]
    for model in models:
        table_name = model.__tablename__
        print(f"\nChecking table: {table_name}")
        
        if table_name not in table_names:
            print(f"  Table {table_name} does not exist in the database!")
            continue
        
        # Get columns from the model
        model_columns = {column.name: column for column in model.__table__.columns}
        print(f"  Model columns: {list(model_columns.keys())}")
        
        # Get columns from the database
        db_columns = {column['name']: column for column in inspector.get_columns(table_name)}
        print(f"  Database columns: {list(db_columns.keys())}")
        
        # Check for missing columns
        missing_columns = set(model_columns.keys()) - set(db_columns.keys())
        if missing_columns:
            print(f"  Missing columns in database: {missing_columns}")
        
        # Check for extra columns
        extra_columns = set(db_columns.keys()) - set(model_columns.keys())
        if extra_columns:
            print(f"  Extra columns in database: {extra_columns}")
    
    print("\nDatabase schema check completed.")

if __name__ == "__main__":
    check_database_schema()