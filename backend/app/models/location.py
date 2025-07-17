"""
SQLAlchemy models for locations.
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, Float
from sqlalchemy.orm import relationship

from ..db.session import Base

class Location(Base):
    """Location model for world map visualization."""
    __tablename__ = "locations"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id"))
    name = Column(String, index=True)
    description = Column(Text, nullable=True)
    x = Column(Float, nullable=True)  # X coordinate
    y = Column(Float, nullable=True)  # Y coordinate
    region = Column(String, nullable=True)
    importance = Column(Integer, default=5)  # 1-10 scale
    
    # Relationships
    novel = relationship("Novel", backref="locations")

class LocationConnection(Base):
    """Location connection model for paths between locations."""
    __tablename__ = "location_connections"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id"))
    source_id = Column(Integer, ForeignKey("locations.id"))
    target_id = Column(Integer, ForeignKey("locations.id"))
    type = Column(String, default="path")  # path, road, river, etc.
    description = Column(Text, nullable=True)
    
    # Relationships
    novel = relationship("Novel", backref="location_connections")
    source = relationship("Location", foreign_keys=[source_id], backref="outgoing_connections")
    target = relationship("Location", foreign_keys=[target_id], backref="incoming_connections")