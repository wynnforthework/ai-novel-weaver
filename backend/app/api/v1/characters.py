"""
Characters API endpoints.
"""

from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ...schemas.character import (
    Character, CharacterCreate, CharacterUpdate, 
    CharacterEntry, CharacterEntryCreate,
    NovelCharacters
)
from ...crud import character as character_crud
from ...crud import novel as novel_crud
from ...db.session import SessionLocal

router = APIRouter()

# --- Dependency Injection ---
def get_db():
    """Dependency to get a synchronous DB session for each request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/{novel_id}/characters", response_model=NovelCharacters)
def get_novel_characters(novel_id: int, db: Session = Depends(get_db)):
    """
    Get all characters and their development for a novel.
    """
    # Check if novel exists
    novel = novel_crud.get_novel(db, novel_id=novel_id)
    if not novel:
        raise HTTPException(status_code=404, detail="Novel not found")
    
    try:
        return character_crud.get_novel_characters_complete(db, novel_id)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve characters: {str(e)}"
        )

@router.get("/{novel_id}/characters/basic", response_model=List[Character])
def get_novel_characters_basic(novel_id: int, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Get basic character information for a novel.
    """
    # Check if novel exists
    novel = novel_crud.get_novel(db, novel_id=novel_id)
    if not novel:
        raise HTTPException(status_code=404, detail="Novel not found")
    
    try:
        return character_crud.get_characters_by_novel(db, novel_id, skip=skip, limit=limit)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve characters: {str(e)}"
        )

@router.post("/{novel_id}/characters", response_model=Character, status_code=status.HTTP_201_CREATED)
def create_novel_character(novel_id: int, character: CharacterCreate, db: Session = Depends(get_db)):
    """
    Create a new character for a novel.
    """
    # Check if novel exists
    novel = novel_crud.get_novel(db, novel_id=novel_id)
    if not novel:
        raise HTTPException(status_code=404, detail="Novel not found")
    
    try:
        return character_crud.create_character(db, character, novel_id)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create character: {str(e)}"
        )

@router.get("/characters/{character_id}", response_model=Character)
def get_character(character_id: int, db: Session = Depends(get_db)):
    """
    Get a specific character by ID.
    """
    character = character_crud.get_character(db, character_id)
    if not character:
        raise HTTPException(status_code=404, detail="Character not found")
    return character

@router.put("/characters/{character_id}", response_model=Character)
def update_character(character_id: int, character_update: CharacterUpdate, db: Session = Depends(get_db)):
    """
    Update a character.
    """
    updated_character = character_crud.update_character(db, character_id, character_update)
    if not updated_character:
        raise HTTPException(status_code=404, detail="Character not found")
    return updated_character

@router.delete("/characters/{character_id}")
def delete_character(character_id: int, db: Session = Depends(get_db)):
    """
    Delete a character.
    """
    success = character_crud.delete_character(db, character_id)
    if not success:
        raise HTTPException(status_code=404, detail="Character not found")
    return {"message": "Character deleted successfully"}

@router.get("/{novel_id}/characters/{character_name}/development")
def get_character_development(novel_id: int, character_name: str, db: Session = Depends(get_db)):
    """
    Get development entries for a specific character.
    """
    # Check if novel exists
    novel = novel_crud.get_novel(db, novel_id=novel_id)
    if not novel:
        raise HTTPException(status_code=404, detail="Novel not found")
    
    try:
        entries = character_crud.get_character_entries_by_character(db, novel_id, character_name)
        return {
            "novel_id": novel_id,
            "character_name": character_name,
            "entries": entries
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve character development: {str(e)}"
        )

@router.get("/{novel_id}/characters/development", response_model=Dict[str, Any])
def get_all_character_development(novel_id: int, db: Session = Depends(get_db)):
    """
    Get development summary for all characters in a novel.
    """
    # Check if novel exists
    novel = novel_crud.get_novel(db, novel_id=novel_id)
    if not novel:
        raise HTTPException(status_code=404, detail="Novel not found")
    
    try:
        return character_crud.get_character_development_summary(db, novel_id)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve character development: {str(e)}"
        ) 