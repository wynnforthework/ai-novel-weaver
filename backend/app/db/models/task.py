"""
任务系统数据库模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Enum, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..session import Base
import enum
from datetime import datetime
from typing import Optional, Dict, Any

class TaskStatus(enum.Enum):
    """任务状态枚举"""
    PENDING = "pending"      # 等待中
    RUNNING = "running"      # 运行中
    COMPLETED = "completed"  # 已完成
    FAILED = "failed"        # 失败
    CANCELLED = "cancelled"  # 已取消
    PAUSED = "paused"       # 暂停

class TaskType(enum.Enum):
    """任务类型枚举"""
    AUTO_NOVEL = "auto_novel"           # 一键写小说
    CHAPTER_GENERATION = "chapter_gen"   # 章节生成
    NOVEL_ANALYSIS = "novel_analysis"    # 小说分析
    VISUALIZATION = "visualization"      # 可视化生成
    EXPORT = "export"                   # 导出任务

class Task(Base):
    """任务表"""
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(String(36), unique=True, index=True, nullable=False)  # UUID
    task_type = Column(Enum(TaskType), nullable=False)
    status = Column(Enum(TaskStatus), default=TaskStatus.PENDING, nullable=False)
    
    # 任务基本信息
    title = Column(String(200), nullable=False)
    description = Column(Text)
    
    # 任务参数和结果
    parameters = Column(JSON, default=dict)  # 任务输入参数
    result = Column(JSON, default=dict)      # 任务结果
    error_message = Column(Text)             # 错误信息
    
    # 进度信息
    progress = Column(Integer, default=0)    # 进度百分比 0-100
    current_step = Column(String(200))       # 当前步骤描述
    total_steps = Column(Integer, default=1) # 总步骤数
    step_details = Column(JSON, default=dict) # 步骤详情
    
    # 关联信息
    novel_id = Column(Integer, nullable=True)  # 暂时移除外键约束
    user_id = Column(String(50), nullable=True)  # 用户ID（如果有用户系统）
    
    # 时间信息
    created_at = Column(DateTime, default=func.now(), nullable=False)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # 任务配置
    priority = Column(Integer, default=0)    # 优先级
    max_retries = Column(Integer, default=3) # 最大重试次数
    retry_count = Column(Integer, default=0) # 当前重试次数
    timeout_seconds = Column(Integer, default=3600)  # 超时时间（秒）
    
    # 关联关系（延迟导入避免循环依赖）
    # novel = relationship("Novel", back_populates="tasks")

class TaskLog(Base):
    """任务日志表"""
    __tablename__ = "task_logs"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(String(36), ForeignKey("tasks.task_id", ondelete="CASCADE"), nullable=False)
    level = Column(String(10), nullable=False)  # INFO, WARNING, ERROR
    message = Column(Text, nullable=False)
    details = Column(JSON, default=dict)
    created_at = Column(DateTime, default=func.now(), nullable=False)
    
    # 关联关系
    task = relationship("Task", backref="logs")