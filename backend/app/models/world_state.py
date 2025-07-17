"""
SQLAlchemy models for world state.
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, JSON, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from ..db.session import Base

class WorldState(Base):
    """World state model for world map visualization."""
    __tablename__ = "world_states"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id"))
    name = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    data = Column(JSON, default=dict)  # Store world data as JSON
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    novel = relationship("Novel", backref="world_states")