import uuid
from sqlalchemy import Column, String, Text, Integer, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from ...db.session import Base

class Novel(Base):
    __tablename__ = "novels"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    high_level_concept = Column(Text)
    # config can store settings like word_count, language, etc.
    config = Column(JSON, default=lambda: {
        "language": "Chinese", 
        "word_count_min": 1000, 
        "word_count_max": 3000,
        "target_word_count": 1000000,
        "chapters_per_arc": 10,
        "auto_novel_chapter_word_count": 1000
    })
    volumes = relationship("Volume", back_populates="novel", cascade="all, delete-orphan")

class Volume(Base):
    __tablename__ = "volumes"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    summary = Column(Text, nullable=True) # Adding the missing summary field
    blueprint = Column(Text)
    novel_id = Column(Integer, ForeignKey("novels.id"))
    novel = relationship("Novel", back_populates="volumes")
    arcs = relationship("Arc", back_populates="volume", cascade="all, delete-orphan")

class Arc(Base):
    __tablename__ = "arcs"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    summary = Column(Text)
    volume_id = Column(Integer, ForeignKey("volumes.id"))
    volume = relationship("Volume", back_populates="arcs")
    chapters = relationship("Chapter", back_populates="arc", cascade="all, delete-orphan")

class Chapter(Base):
    __tablename__ = "chapters"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    summary = Column(Text)
    content = Column(Text)
    version = Column(Integer, default=1)
    arc_id = Column(Integer, ForeignKey("arcs.id"))
    arc = relationship("Arc", back_populates="chapters") 