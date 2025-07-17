"""
SQLAlchemy models for character development.
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, Float, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from ..db.session import Base

class CharacterDevelopment(Base):
    """Character development model for character arc visualization."""
    __tablename__ = "character_developments"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id"))
    character_id = Column(Integer, ForeignKey("characters.id"))
    chapter_id = Column(Integer, ForeignKey("chapters.id"), nullable=True)
    emotional_state = Column(Float, default=5.0)  # 1-10 scale
    power = Column(Float, default=5.0)  # 1-10 scale
    morality = Column(Float, default=5.0)  # 1-10 scale
    confidence = Column(Float, default=5.0)  # 1-10 scale
    relationships = Column(Float, default=5.0)  # 1-10 scale
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    novel = relationship("Novel", backref="character_developments")
    character = relationship("Character", backref="developments")
    chapter = relationship("Chapter", backref="character_developments")