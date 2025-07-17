"""
SQLAlchemy models for events.
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime

from ..db.session import Base

class Event(Base):
    """Event model for timeline visualization."""
    __tablename__ = "events"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id"))
    chapter_id = Column(Integer, ForeignKey("chapters.id"), nullable=True)
    title = Column(String, index=True)
    description = Column(Text, nullable=True)
    date = Column(String, nullable=True)  # Story date, not real date
    is_flashback = Column(Boolean, default=False)
    importance = Column(Integer, default=5)  # 1-10 scale
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    novel = relationship("Novel", backref="events")
    chapter = relationship("Chapter", backref="events")