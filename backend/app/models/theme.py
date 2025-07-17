"""
SQLAlchemy models for themes.
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, Float
from sqlalchemy.orm import relationship

from ..db.session import Base

class Theme(Base):
    """Theme model for theme analysis visualization."""
    __tablename__ = "themes"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id"))
    name = Column(String, index=True)
    description = Column(Text, nullable=True)
    category = Column(String, nullable=True)  # love, power, redemption, etc.
    importance = Column(Integer, default=5)  # 1-10 scale
    
    # Relationships
    novel = relationship("Novel", backref="themes")

class ThemePresence(Base):
    """Theme presence model for tracking themes in chapters."""
    __tablename__ = "theme_presences"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id"))
    theme_id = Column(Integer, ForeignKey("themes.id"))
    chapter_id = Column(Integer, ForeignKey("chapters.id"))
    strength = Column(Float, default=5.0)  # 1-10 scale
    notes = Column(Text, nullable=True)
    
    # Relationships
    novel = relationship("Novel", backref="theme_presences")
    theme = relationship("Theme", backref="presences")
    chapter = relationship("Chapter", backref="theme_presences")
    
    @classmethod
    def get_by_theme_and_chapter(cls, theme_id: int, chapter_id: int):
        """Get theme presence by theme and chapter IDs."""
        # This would normally use a database session, but for now return None
        return None