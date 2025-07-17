"""
SQLAlchemy models for novels.
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, Boolean, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from ..db.session import Base

class Novel(Base):
    """Novel model."""
    __tablename__ = "novels"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    high_level_concept = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    volumes = relationship("Volume", back_populates="novel", cascade="all, delete-orphan")
    config = relationship("NovelConfig", back_populates="novel", uselist=False, cascade="all, delete-orphan")

class NovelConfig(Base):
    """Novel configuration model."""
    __tablename__ = "novel_configs"

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id"))
    language = Column(String, default="zh")
    word_count_min = Column(Integer, default=1000)
    word_count_max = Column(Integer, default=2000)
    
    # Relationships
    novel = relationship("Novel", back_populates="config")

class Volume(Base):
    """Volume model."""
    __tablename__ = "volumes"

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id"))
    title = Column(String)
    blueprint = Column(Text)
    
    # Relationships
    novel = relationship("Novel", back_populates="volumes")
    arcs = relationship("Arc", back_populates="volume", cascade="all, delete-orphan")

class Arc(Base):
    """Arc model."""
    __tablename__ = "arcs"

    id = Column(Integer, primary_key=True, index=True)
    volume_id = Column(Integer, ForeignKey("volumes.id"))
    title = Column(String)
    summary = Column(Text)
    
    # Relationships
    volume = relationship("Volume", back_populates="arcs")
    chapters = relationship("Chapter", back_populates="arc", cascade="all, delete-orphan")

class Chapter(Base):
    """Chapter model."""
    __tablename__ = "chapters"

    id = Column(Integer, primary_key=True, index=True)
    arc_id = Column(Integer, ForeignKey("arcs.id"))
    title = Column(String)
    summary = Column(Text)
    content = Column(Text)
    version = Column(Integer, default=1)
    
    # Relationships
    arc = relationship("Arc", back_populates="chapters")