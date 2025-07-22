"""
智能体数据管理服务
"""

import json
import logging
from typing import Dict, List, Optional, Any
from sqlalchemy.orm import Session
from datetime import datetime

from ..models.agent_data import AgentData, AgentSession, AgentType, DataType, SessionType
from ..models.novel import Novel

logger = logging.getLogger(__name__)


class AgentDataService:
    """智能体数据管理服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def save_agent_data(self, novel_id: int, agent_type: str, data_type: str, 
                       content: Dict[str, Any], data_key: Optional[str] = None) -> AgentData:
        """
        保存智能体数据
        
        Args:
            novel_id: 小说ID
            agent_type: 智能体类型
            data_type: 数据类型
            content: 数据内容
            data_key: 数据键（可选）
            
        Returns:
            保存的AgentData对象
        """
        try:
            # 检查是否已存在相同的数据
            existing = self.db.query(AgentData).filter(
                AgentData.novel_id == novel_id,
                AgentData.agent_type == agent_type,
                AgentData.data_type == data_type,
                AgentData.data_key == data_key
            ).first()
            
            if existing:
                # 更新现有数据
                existing.content = content
                existing.version += 1
                existing.updated_at = datetime.utcnow()
                self.db.commit()
                self.db.refresh(existing)
                logger.info(f"Updated agent data: {agent_type}.{data_type} for novel {novel_id}")
                return existing
            else:
                # 创建新数据
                agent_data = AgentData(
                    novel_id=novel_id,
                    agent_type=agent_type,
                    data_type=data_type,
                    data_key=data_key,
                    content=content
                )
                self.db.add(agent_data)
                self.db.commit()
                self.db.refresh(agent_data)
                logger.info(f"Saved new agent data: {agent_type}.{data_type} for novel {novel_id}")
                return agent_data
                
        except Exception as e:
            logger.error(f"Failed to save agent data: {e}")
            self.db.rollback()
            raise
    
    def get_agent_data(self, novel_id: int, agent_type: Optional[str] = None, 
                      data_type: Optional[str] = None, data_key: Optional[str] = None) -> List[AgentData]:
        """
        获取智能体数据
        
        Args:
            novel_id: 小说ID
            agent_type: 智能体类型（可选）
            data_type: 数据类型（可选）
            data_key: 数据键（可选）
            
        Returns:
            AgentData对象列表
        """
        query = self.db.query(AgentData).filter(AgentData.novel_id == novel_id)
        
        if agent_type:
            query = query.filter(AgentData.agent_type == agent_type)
        if data_type:
            query = query.filter(AgentData.data_type == data_type)
        if data_key:
            query = query.filter(AgentData.data_key == data_key)
            
        return query.order_by(AgentData.updated_at.desc()).all()
    
    def get_latest_agent_data(self, novel_id: int, agent_type: str, data_type: str, 
                             data_key: Optional[str] = None) -> Optional[AgentData]:
        """
        获取最新的智能体数据
        
        Args:
            novel_id: 小说ID
            agent_type: 智能体类型
            data_type: 数据类型
            data_key: 数据键（可选）
            
        Returns:
            最新的AgentData对象或None
        """
        query = self.db.query(AgentData).filter(
            AgentData.novel_id == novel_id,
            AgentData.agent_type == agent_type,
            AgentData.data_type == data_type
        )
        
        if data_key:
            query = query.filter(AgentData.data_key == data_key)
            
        return query.order_by(AgentData.updated_at.desc()).first()
    
    def create_agent_session(self, novel_id: int, session_type: str, agent_type: str,
                           input_data: Optional[Dict[str, Any]] = None) -> AgentSession:
        """
        创建智能体会话
        
        Args:
            novel_id: 小说ID
            session_type: 会话类型
            agent_type: 智能体类型
            input_data: 输入数据（可选）
            
        Returns:
            创建的AgentSession对象
        """
        try:
            session = AgentSession(
                novel_id=novel_id,
                session_type=session_type,
                agent_type=agent_type,
                input_data=input_data,
                status="running"
            )
            self.db.add(session)
            self.db.commit()
            self.db.refresh(session)
            logger.info(f"Created agent session: {session_type}.{agent_type} for novel {novel_id}")
            return session
            
        except Exception as e:
            logger.error(f"Failed to create agent session: {e}")
            self.db.rollback()
            raise
    
    def complete_agent_session(self, session_id: int, output_data: Dict[str, Any], 
                              execution_time: Optional[int] = None, 
                              error_message: Optional[str] = None) -> AgentSession:
        """
        完成智能体会话
        
        Args:
            session_id: 会话ID
            output_data: 输出数据
            execution_time: 执行时间（毫秒）
            error_message: 错误信息（可选）
            
        Returns:
            更新的AgentSession对象
        """
        try:
            session = self.db.query(AgentSession).filter(AgentSession.id == session_id).first()
            if not session:
                raise ValueError(f"Session {session_id} not found")
            
            session.output_data = output_data
            session.execution_time = execution_time
            session.error_message = error_message
            session.status = "failed" if error_message else "completed"
            session.completed_at = datetime.utcnow()
            
            self.db.commit()
            self.db.refresh(session)
            logger.info(f"Completed agent session {session_id} with status: {session.status}")
            return session
            
        except Exception as e:
            logger.error(f"Failed to complete agent session: {e}")
            self.db.rollback()
            raise
    
    def get_agent_sessions(self, novel_id: int, session_type: Optional[str] = None,
                          agent_type: Optional[str] = None) -> List[AgentSession]:
        """
        获取智能体会话列表
        
        Args:
            novel_id: 小说ID
            session_type: 会话类型（可选）
            agent_type: 智能体类型（可选）
            
        Returns:
            AgentSession对象列表
        """
        query = self.db.query(AgentSession).filter(AgentSession.novel_id == novel_id)
        
        if session_type:
            query = query.filter(AgentSession.session_type == session_type)
        if agent_type:
            query = query.filter(AgentSession.agent_type == agent_type)
            
        return query.order_by(AgentSession.created_at.desc()).all()
    
    def get_all_agent_data_for_novel(self, novel_id: int) -> Dict[str, Any]:
        """
        获取小说的所有智能体数据，按类型组织
        
        Args:
            novel_id: 小说ID
            
        Returns:
            按智能体类型和数据类型组织的数据字典
        """
        agent_data_list = self.get_agent_data(novel_id)
        
        result = {}
        for data in agent_data_list:
            if data.agent_type not in result:
                result[data.agent_type] = {}
            
            if data.data_type not in result[data.agent_type]:
                result[data.agent_type][data.data_type] = {}
            
            key = data.data_key or "default"
            result[data.agent_type][data.data_type][key] = {
                "content": data.content,
                "version": data.version,
                "updated_at": data.updated_at.isoformat(),
                "created_at": data.created_at.isoformat()
            }
        
        return result
