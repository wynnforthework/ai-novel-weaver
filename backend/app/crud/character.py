"""
CRUD operations for characters.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_

from ..models.character import Character
from ..db.models.memory import CharacterEntry
from ..schemas.character import CharacterCreate, CharacterUpdate, CharacterDevelopment

def get_characters_by_novel(db: Session, novel_id: int, skip: int = 0, limit: int = 100) -> List[Character]:
    """Get all characters for a novel."""
    try:
        return db.query(Character).filter(Character.novel_id == novel_id).offset(skip).limit(limit).all()
    except Exception as e:
        print(f"Warning: Could not query characters table: {e}")
        return []

def get_character(db: Session, character_id: int) -> Optional[Character]:
    """Get a character by ID."""
    return db.query(Character).filter(Character.id == character_id).first()

def create_character(db: Session, character: CharacterCreate, novel_id: int) -> Character:
    """Create a new character."""
    db_character = Character(**character.model_dump(), novel_id=novel_id)
    db.add(db_character)
    db.commit()
    db.refresh(db_character)
    return db_character

def update_character(db: Session, character_id: int, character_update: CharacterUpdate) -> Optional[Character]:
    """Update a character."""
    db_character = get_character(db, character_id)
    if not db_character:
        return None
    
    update_data = character_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_character, field, value)
    
    db.commit()
    db.refresh(db_character)
    return db_character

def delete_character(db: Session, character_id: int) -> bool:
    """Delete a character."""
    db_character = get_character(db, character_id)
    if not db_character:
        return False
    
    db.delete(db_character)
    db.commit()
    return True

def get_character_entries_by_novel(db: Session, novel_id: int, skip: int = 0, limit: int = 100) -> List[CharacterEntry]:
    """Get all character entries for a novel."""
    try:
        return db.query(CharacterEntry).filter(CharacterEntry.novel_id == novel_id).offset(skip).limit(limit).all()
    except Exception as e:
        print(f"Warning: Could not query character_entries table: {e}")
        return []

def get_character_entries_by_character(db: Session, novel_id: int, character_name: str) -> List[CharacterEntry]:
    """Get all entries for a specific character in a novel."""
    try:
        return db.query(CharacterEntry).filter(
            and_(CharacterEntry.novel_id == novel_id, CharacterEntry.character_name == character_name)
        ).all()
    except Exception as e:
        print(f"Warning: Could not query character entries: {e}")
        return []

def create_character_entry(db: Session, entry: Dict[str, Any], novel_id: int) -> CharacterEntry:
    """Create a new character entry."""
    db_entry = CharacterEntry(**entry, novel_id=novel_id)
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)
    return db_entry

def get_character_development_summary(db: Session, novel_id: int) -> Dict[str, CharacterDevelopment]:
    """Get character development summary for a novel."""
    entries = get_character_entries_by_novel(db, novel_id)
    
    development_summary = {}
    
    for entry in entries:
        character_name = entry.character_name
        if character_name not in development_summary:
            development_summary[character_name] = CharacterDevelopment(character_name=character_name)
        
        # Add the entry to the appropriate category
        if entry.entry_type == "new_goals":
            development_summary[character_name].new_goals.append(entry.entry_value)
        elif entry.entry_type == "new_relationships":
            development_summary[character_name].new_relationships.append(entry.entry_value)
        elif entry.entry_type == "new_traits":
            development_summary[character_name].new_traits.append(entry.entry_value)
        elif entry.entry_type == "key_actions":
            development_summary[character_name].key_actions.append(entry.entry_value)
        elif entry.entry_type == "emotional_changes":
            development_summary[character_name].emotional_changes.append(entry.entry_value)
        elif entry.entry_type == "inner_conflicts":
            development_summary[character_name].inner_conflicts.append(entry.entry_value)
        elif entry.entry_type == "important_dialogues":
            development_summary[character_name].important_dialogues.append(entry.entry_value)
    
    return development_summary

def get_novel_characters_complete(db: Session, novel_id: int) -> Dict[str, Any]:
    """Get complete character information for a novel including development."""
    characters = get_characters_by_novel(db, novel_id)
    development_summary = get_character_development_summary(db, novel_id)
    
    return {
        "novel_id": novel_id,
        "characters": characters,
        "character_development": development_summary,
        "total_characters": len(characters)
    } 