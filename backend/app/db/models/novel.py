import uuid
from sqlalchemy import Column, String, Text, Integer, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from ...db.session import Base
from ...core.config_manager import get_config_manager

# 获取配置管理器
_config_manager = get_config_manager()

class Novel(Base):
    __tablename__ = "novels"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    high_level_concept = Column(Text)
    # config can store settings like word_count, language, etc.
    config = Column(JSON, default=lambda: _config_manager.get_default_novel_config())
    
    volumes = relationship("Volume", back_populates="novel", cascade="all, delete-orphan")

class Volume(Base):
    __tablename__ = "volumes"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    summary = Column(Text)
    blueprint = Column(Text)
    order = Column(Integer)
    novel_id = Column(Integer, ForeignKey("novels.id"))

    novel = relationship("Novel", back_populates="volumes")
    arcs = relationship("Arc", back_populates="volume", cascade="all, delete-orphan")

class Arc(Base):
    __tablename__ = "arcs"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    summary = Column(Text)
    order = Column(Integer)
    volume_id = Column(Integer, ForeignKey("volumes.id"))

    volume = relationship("Volume", back_populates="arcs")
    chapters = relationship("Chapter", back_populates="arc", cascade="all, delete-orphan")

class Chapter(Base):
    __tablename__ = "chapters"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    summary = Column(Text)
    content = Column(Text)
    order = Column(Integer)
    arc_id = Column(Integer, ForeignKey("arcs.id"))

    arc = relationship("Arc", back_populates="chapters") 