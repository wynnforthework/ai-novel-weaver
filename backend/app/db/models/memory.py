"""
记忆系统的数据库模型
"""
from sqlalchemy import Column, Integer, String, Text, ForeignKey, JSON, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..session import Base

class NovelMemory(Base):
    """小说记忆表，存储整体记忆状态"""
    __tablename__ = "novel_memories"

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id", ondelete="CASCADE"), nullable=False)
    world_state = Column(JSON, nullable=False, default=dict)
    characters = Column(JSON, nullable=False, default=dict)
    story_progress = Column(JSON, nullable=False, default=dict)
    blueprint = Column(JSON, nullable=False, default=dict)
    quality_metrics = Column(JSON, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 关系
    novel = relationship("Novel", overlaps="memory")  # Added overlaps to silence warning
    recent_chapters = relationship("RecentChapterMemory", back_populates="novel_memory", cascade="all, delete-orphan")

class RecentChapterMemory(Base):
    """最近章节记忆表，存储最近章节的摘要"""
    __tablename__ = "recent_chapter_memories"

    id = Column(Integer, primary_key=True, index=True)
    novel_memory_id = Column(Integer, ForeignKey("novel_memories.id", ondelete="CASCADE"), nullable=False)
    chapter_id = Column(Integer, ForeignKey("chapters.id", ondelete="CASCADE"), nullable=False)
    title = Column(String, nullable=False)
    summary = Column(Text, nullable=False)
    order = Column(Integer, nullable=False)  # 用于排序
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 关系
    novel_memory = relationship("NovelMemory", back_populates="recent_chapters")
    chapter = relationship("Chapter")

class WorldStateEntry(Base):
    """世界状态条目表，存储世界状态的详细信息"""
    __tablename__ = "world_state_entries"

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id", ondelete="CASCADE"), nullable=False)
    category = Column(String, nullable=False)  # locations, items, lore, factions, environment
    name = Column(String, nullable=True)  # 对于有名称的条目，如地点、物品、组织等
    description = Column(Text, nullable=False)
    chapter_id = Column(Integer, ForeignKey("chapters.id"), nullable=True)  # 首次出现的章节
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 关系
    novel = relationship("Novel")
    chapter = relationship("Chapter")

class CharacterEntry(Base):
    """角色条目表，存储角色的详细信息"""
    __tablename__ = "character_entries"

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id", ondelete="CASCADE"), nullable=False)
    character_name = Column(String, nullable=False)
    entry_type = Column(String, nullable=False)  # new_goals, new_relationships, new_traits, key_actions, emotional_changes, inner_conflicts, key_dialogues
    entry_value = Column(Text, nullable=False)
    chapter_id = Column(Integer, ForeignKey("chapters.id"), nullable=True)  # 相关章节
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 关系
    novel = relationship("Novel")
    chapter = relationship("Chapter")