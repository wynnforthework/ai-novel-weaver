"""
SQLAlchemy models for characters.
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, Float, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from ..db.session import Base

class Character(Base):
    """Character model."""
    __tablename__ = "characters"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id"))
    name = Column(String, index=True)
    role = Column(String, default="supporting")  # protagonist, antagonist, supporting
    description = Column(Text, nullable=True)
    importance = Column(Integer, default=5)  # 1-10 scale
    age = Column(String, nullable=True)
    gender = Column(String, nullable=True)
    occupation = Column(String, nullable=True)
    background = Column(Text, nullable=True)
    # created_at = Column(DateTime(timezone=True), server_default=func.now())
    # updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    novel = relationship("Novel", backref="characters")