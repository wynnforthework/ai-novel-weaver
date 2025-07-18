"""
Pydantic schemas for character-related data.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime

class CharacterBase(BaseModel):
    """Base character schema."""
    name: str
    role: str = "supporting"  # protagonist, antagonist, supporting
    description: Optional[str] = None
    importance: int = 5  # 1-10 scale
    age: Optional[str] = None
    gender: Optional[str] = None
    occupation: Optional[str] = None
    background: Optional[str] = None

class CharacterCreate(CharacterBase):
    """Schema for creating a new character."""
    pass

class CharacterUpdate(BaseModel):
    """Schema for updating a character."""
    name: Optional[str] = None
    role: Optional[str] = None
    description: Optional[str] = None
    importance: Optional[int] = None
    age: Optional[str] = None
    gender: Optional[str] = None
    occupation: Optional[str] = None
    background: Optional[str] = None

class Character(CharacterBase):
    """Schema for character response."""
    id: int
    novel_id: int
    # created_at: Optional[datetime] = None
    # updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class CharacterEntryBase(BaseModel):
    """Base character entry schema."""
    character_name: str
    entry_type: str  # new_goals, new_relationships, new_traits, key_actions, emotional_changes, inner_conflicts, key_dialogues
    entry_value: str
    chapter_id: Optional[int] = None

class CharacterEntryCreate(CharacterEntryBase):
    """Schema for creating a new character entry."""
    pass

class CharacterEntry(CharacterEntryBase):
    """Schema for character entry response."""
    id: int
    novel_id: int
    created_at: datetime

    class Config:
        from_attributes = True

class CharacterDevelopment(BaseModel):
    """Schema for character development summary."""
    character_name: str
    new_goals: List[str] = []
    new_relationships: List[str] = []
    new_traits: List[str] = []
    key_actions: List[str] = []
    emotional_changes: List[str] = []
    inner_conflicts: List[str] = []
    important_dialogues: List[str] = []

class NovelCharacters(BaseModel):
    """Schema for novel characters response."""
    novel_id: int
    characters: List[Character] = []
    character_development: Dict[str, CharacterDevelopment] = {}
    total_characters: int = 0 