"""
智能体数据模型
用于存储各个智能体生成的数据
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from ..db.session import Base


class AgentData(Base):
    """智能体数据模型"""
    __tablename__ = "agent_data"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id"), nullable=False)
    agent_type = Column(String, nullable=False)  # 智能体类型：blueprint, character, world_state等
    data_type = Column(String, nullable=False)   # 数据类型：blueprint, character_profile, world_state等
    data_key = Column(String, nullable=True)     # 数据键（如角色名、地点名等）
    content = Column(JSON, nullable=False)       # 存储的JSON数据
    version = Column(Integer, default=1)         # 数据版本
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    novel = relationship("Novel", back_populates="agent_data")


class AgentSession(Base):
    """智能体会话模型 - 记录智能体的执行历史"""
    __tablename__ = "agent_sessions"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id"), nullable=False)
    session_type = Column(String, nullable=False)  # 会话类型：initialization, chapter_creation等
    agent_type = Column(String, nullable=False)    # 智能体类型
    input_data = Column(JSON, nullable=True)       # 输入数据
    output_data = Column(JSON, nullable=True)      # 输出数据
    status = Column(String, default="pending")     # 状态：pending, running, completed, failed
    error_message = Column(Text, nullable=True)    # 错误信息
    execution_time = Column(Integer, nullable=True) # 执行时间（毫秒）
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    
    # 关系
    novel = relationship("Novel", back_populates="agent_sessions")


# 智能体数据类型常量
class AgentType:
    CONFIG_ARCHITECT = "config_architect"
    STORY_BLUEPRINT = "story_blueprint"
    CHARACTER = "character"
    WORLD_STATE = "world_state"
    ARC_OUTLINE = "arc_outline"
    SUMMARY = "summary"
    CONTENT = "content"
    ANALYSIS = "analysis"
    PLANNING = "planning"
    IMPROVE = "improve"


class DataType:
    # ConfigArchitectAgent
    NOVEL_CONFIG = "novel_config"
    
    # StoryBlueprintAgent
    STORY_BLUEPRINT = "story_blueprint"
    VOLUME_OUTLINE = "volume_outline"
    
    # CharacterAgent
    CHARACTER_PROFILE = "character_profile"
    CHARACTER_DEVELOPMENT = "character_development"
    CHARACTER_RELATIONSHIPS = "character_relationships"
    
    # WorldStateAgent
    WORLD_STATE = "world_state"
    LOCATION_INFO = "location_info"
    WORLD_EVENTS = "world_events"
    
    # ArcOutlineAgent
    ARC_OUTLINE = "arc_outline"
    ARC_STRUCTURE = "arc_structure"
    
    # SummaryAgent
    CHAPTER_SUMMARY = "chapter_summary"
    CHAPTER_OUTLINE = "chapter_outline"
    
    # ContentAgent
    CHAPTER_CONTENT = "chapter_content"
    DIALOGUE = "dialogue"
    
    # AnalysisAgent
    QUALITY_ANALYSIS = "quality_analysis"
    STYLE_ANALYSIS = "style_analysis"
    
    # PlanningAgent
    NEXT_STEPS = "next_steps"
    STORY_PLANNING = "story_planning"


class SessionType:
    INITIALIZATION = "initialization"
    CHAPTER_CREATION = "chapter_creation"
    CHARACTER_DEVELOPMENT = "character_development"
    WORLD_BUILDING = "world_building"
    STORY_PLANNING = "story_planning"
    QUALITY_ANALYSIS = "quality_analysis"
    CONTENT_IMPROVEMENT = "content_improvement"
