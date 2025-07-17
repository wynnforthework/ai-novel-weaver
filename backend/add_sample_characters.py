#!/usr/bin/env python3
"""
Script to add sample character and relationship data for testing.
"""
import os
import sys
from sqlalchemy.orm import Session

# Add the parent directory to the path so we can import the app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import SessionLocal
from app.models.character import Character
from app.models.relationship import Relationship
from app.models.novel import Novel

def add_sample_data():
    """Add sample character and relationship data for testing."""
    print("Adding sample character and relationship data...")
    
    # Create a new session
    db = SessionLocal()
    
    try:
        # Get all novels
        novels = db.query(Novel).all()
        
        if not novels:
            print("No novels found in the database. Please create a novel first.")
            return
        
        # For each novel, add sample characters and relationships
        for novel in novels:
            print(f"Adding sample data for novel: {novel.title} (ID: {novel.id})")
            
            # Check if characters already exist for this novel
            existing_characters = db.query(Character).filter(Character.novel_id == novel.id).all()
            if existing_characters:
                print(f"Characters already exist for novel {novel.id}. Skipping character creation.")
                continue
            
            # Add sample characters
            characters = [
                Character(
                    novel_id=novel.id,
                    name="主角",
                    role="protagonist",
                    description="小说的主要角色",
                    importance=10,
                    age="25",
                    gender="男",
                    occupation="冒险家",
                    background="来自一个普通家庭，但有着不平凡的命运。"
                ),
                Character(
                    novel_id=novel.id,
                    name="反派",
                    role="antagonist",
                    description="小说的主要反派",
                    importance=9,
                    age="40",
                    gender="男",
                    occupation="邪恶组织领袖",
                    background="曾经是一位受人尊敬的领袖，但被权力腐蚀。"
                ),
                Character(
                    novel_id=novel.id,
                    name="女主角",
                    role="protagonist",
                    description="小说的女主角",
                    importance=9,
                    age="23",
                    gender="女",
                    occupation="医生",
                    background="医学天才，有着治愈他人的能力。"
                ),
                Character(
                    novel_id=novel.id,
                    name="导师",
                    role="supporting",
                    description="主角的导师",
                    importance=7,
                    age="60",
                    gender="男",
                    occupation="退休武术大师",
                    background="一生致力于武术的研究和传承。"
                ),
                Character(
                    novel_id=novel.id,
                    name="朋友",
                    role="supporting",
                    description="主角的好朋友",
                    importance=6,
                    age="25",
                    gender="男",
                    occupation="商人",
                    background="聪明机智，善于交际。"
                ),
            ]
            
            # Add characters to the database
            db.add_all(characters)
            db.commit()
            
            # Refresh to get the IDs
            for character in characters:
                db.refresh(character)
            
            # Create a character map for easy lookup
            character_map = {character.name: character for character in characters}
            
            # Add sample relationships
            relationships = [
                Relationship(
                    novel_id=novel.id,
                    source_id=character_map["主角"].id,
                    target_id=character_map["女主角"].id,
                    type="lover",
                    description="相爱的伴侣",
                    strength=9
                ),
                Relationship(
                    novel_id=novel.id,
                    source_id=character_map["主角"].id,
                    target_id=character_map["反派"].id,
                    type="enemy",
                    description="宿敌",
                    strength=10
                ),
                Relationship(
                    novel_id=novel.id,
                    source_id=character_map["主角"].id,
                    target_id=character_map["导师"].id,
                    type="mentor",
                    description="师徒关系",
                    strength=8
                ),
                Relationship(
                    novel_id=novel.id,
                    source_id=character_map["主角"].id,
                    target_id=character_map["朋友"].id,
                    type="friend",
                    description="挚友",
                    strength=7
                ),
                Relationship(
                    novel_id=novel.id,
                    source_id=character_map["女主角"].id,
                    target_id=character_map["反派"].id,
                    type="enemy",
                    description="敌人",
                    strength=7
                ),
                Relationship(
                    novel_id=novel.id,
                    source_id=character_map["女主角"].id,
                    target_id=character_map["朋友"].id,
                    type="friend",
                    description="朋友",
                    strength=6
                ),
                Relationship(
                    novel_id=novel.id,
                    source_id=character_map["导师"].id,
                    target_id=character_map["反派"].id,
                    type="enemy",
                    description="老对手",
                    strength=8
                ),
            ]
            
            # Add relationships to the database
            db.add_all(relationships)
            db.commit()
            
            print(f"Added {len(characters)} characters and {len(relationships)} relationships for novel {novel.id}")
        
        print("Sample data added successfully.")
    
    except Exception as e:
        print(f"Error adding sample data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    add_sample_data()