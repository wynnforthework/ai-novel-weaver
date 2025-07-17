"""
SQLAlchemy models for character relationships.
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, Float
from sqlalchemy.orm import relationship

from ..db.session import Base

class Relationship(Base):
    """Character relationship model."""
    __tablename__ = "relationships"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id"))
    source_id = Column(Integer, ForeignKey("characters.id"))
    target_id = Column(Integer, ForeignKey("characters.id"))
    type = Column(String, default="unknown")  # family, friend, enemy, lover, etc.
    description = Column(Text, nullable=True)
    strength = Column(Integer, default=5)  # 1-10 scale
    
    # Relationships
    novel = relationship("Novel", backref="relationships")
    source = relationship("Character", foreign_keys=[source_id], backref="outgoing_relationships")
    target = relationship("Character", foreign_keys=[target_id], backref="incoming_relationships")