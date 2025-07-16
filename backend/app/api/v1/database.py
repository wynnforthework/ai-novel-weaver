from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from ...crud import database as database_crud
from ...db.session import get_db

router = APIRouter()

@router.post("/fix-schema")
def fix_database_schema(db: Session = Depends(get_db)):
    """Fix database schema by adding missing columns."""
    try:
        # Check current schema
        result = db.execute(text("PRAGMA table_info(volumes)"))
        columns = [row[1] for row in result.fetchall()]
        
        changes_made = []
        
        # Add order column if it doesn't exist
        if 'order' not in columns:
            db.execute(text("ALTER TABLE volumes ADD COLUMN 'order' INTEGER"))
            changes_made.append("Added 'order' column to volumes table")
        
        # Add blueprint column if it doesn't exist
        if 'blueprint' not in columns:
            db.execute(text("ALTER TABLE volumes ADD COLUMN 'blueprint' TEXT"))
            changes_made.append("Added 'blueprint' column to volumes table")
        
        # Commit changes
        db.commit()
        
        return {
            "success": True,
            "message": "Database schema updated successfully",
            "changes_made": changes_made,
            "current_columns": columns
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error updating database schema: {str(e)}")

@router.post("/clear", status_code=status.HTTP_204_NO_CONTENT)
def clear_all_data(db: Session = Depends(get_db)):
    """
    Deletes all data from the database.
    """
    database_crud.clear_database(db)
    return 