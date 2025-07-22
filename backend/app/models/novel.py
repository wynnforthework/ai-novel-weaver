"""
SQLAlchemy models for novels.
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, Boolean, DateTime, JSON
from sqlalchemy.orm import relationship
from datetime import datetime

from ..db.session import Base



class Novel(Base):
    """Novel model."""
    __tablename__ = "novels"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    high_level_concept = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    # config can store settings like word_count, language, etc.
    config = Column(JSON, default=lambda: {
        "language": "Chinese", 
        "word_count_min": 1000, 
        "word_count_max": 3000,
        "target_word_count": 1000000,
        "chapters_per_arc": 10,
        "auto_novel_chapter_word_count": 1000
    })
    
    # Relationships
    volumes = relationship("Volume", back_populates="novel", cascade="all, delete-orphan")
    novel_config = relationship("NovelConfig", back_populates="novel", uselist=False, cascade="all, delete-orphan")
    agent_data = relationship("AgentData", back_populates="novel", cascade="all, delete-orphan")
    agent_sessions = relationship("AgentSession", back_populates="novel", cascade="all, delete-orphan")
    # memory = relationship("NovelMemory", uselist=False, cascade="all, delete-orphan", overlaps="novel")  # 暂时注释避免循环依赖
    # tasks = relationship("Task", back_populates="novel", cascade="all, delete-orphan")  # 暂时注释避免循环依赖

class NovelConfig(Base):
    """Novel configuration model."""
    __tablename__ = "novel_configs"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id"))
    language = Column(String, default="zh")
    word_count_min = Column(Integer, default=1000)
    word_count_max = Column(Integer, default=2000)
    
    # Relationships
    novel = relationship("Novel", back_populates="novel_config")

class Volume(Base):
    """Volume model."""
    __tablename__ = "volumes"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id"))
    title = Column(String)
    summary = Column(Text, nullable=True)  # Added to match database schema
    blueprint = Column(Text)
    order = Column(Integer, nullable=True)  # Added to match database schema
    
    # Relationships
    novel = relationship("Novel", back_populates="volumes")
    arcs = relationship("Arc", back_populates="volume", cascade="all, delete-orphan")

class Arc(Base):
    """Arc model."""
    __tablename__ = "arcs"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    volume_id = Column(Integer, ForeignKey("volumes.id"))
    title = Column(String)
    summary = Column(Text)
    order = Column(Integer, nullable=True)  # Added to match database schema
    
    # Relationships
    volume = relationship("Volume", back_populates="arcs")
    chapters = relationship("Chapter", back_populates="arc", cascade="all, delete-orphan")

class Chapter(Base):
    """Chapter model."""
    __tablename__ = "chapters"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    arc_id = Column(Integer, ForeignKey("arcs.id"))
    title = Column(String)
    summary = Column(Text)
    content = Column(Text)
    version = Column(Integer, default=1)
    order = Column(Integer, nullable=True)  # Added to match database schema
    
    # Relationships
    arc = relationship("Arc", back_populates="chapters")