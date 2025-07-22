"""
智能体数据API
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, List, Optional, Any

from ...db.session import get_db
from ...services.agent_data_service import AgentDataService
from ...models.agent_data import AgentData, AgentSession, AgentType, DataType, SessionType
from ...models.novel import Novel

router = APIRouter()


@router.get("/novels/{novel_id}/agent-data")
def get_novel_agent_data(
    novel_id: int,
    agent_type: Optional[str] = None,
    data_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取小说的智能体数据"""
    try:
        # 验证小说是否存在
        novel = db.query(Novel).filter(Novel.id == novel_id).first()
        if not novel:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Novel not found"
            )
        
        agent_data_service = AgentDataService(db)
        
        if agent_type or data_type:
            # 获取特定类型的数据
            agent_data_list = agent_data_service.get_agent_data(
                novel_id=novel_id,
                agent_type=agent_type,
                data_type=data_type
            )
            
            return {
                "novel_id": novel_id,
                "agent_type": agent_type,
                "data_type": data_type,
                "data": [
                    {
                        "id": data.id,
                        "data_key": data.data_key,
                        "content": data.content,
                        "version": data.version,
                        "created_at": data.created_at.isoformat(),
                        "updated_at": data.updated_at.isoformat()
                    }
                    for data in agent_data_list
                ]
            }
        else:
            # 获取所有智能体数据
            all_data = agent_data_service.get_all_agent_data_for_novel(novel_id)
            return {
                "novel_id": novel_id,
                "agent_data": all_data
            }
            
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get agent data: {str(e)}"
        )


@router.get("/novels/{novel_id}/agent-sessions")
def get_novel_agent_sessions(
    novel_id: int,
    session_type: Optional[str] = None,
    agent_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取小说的智能体会话历史"""
    try:
        # 验证小说是否存在
        novel = db.query(Novel).filter(Novel.id == novel_id).first()
        if not novel:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Novel not found"
            )
        
        agent_data_service = AgentDataService(db)
        sessions = agent_data_service.get_agent_sessions(
            novel_id=novel_id,
            session_type=session_type,
            agent_type=agent_type
        )
        
        return {
            "novel_id": novel_id,
            "sessions": [
                {
                    "id": session.id,
                    "session_type": session.session_type,
                    "agent_type": session.agent_type,
                    "status": session.status,
                    "input_data": session.input_data,
                    "output_data": session.output_data,
                    "error_message": session.error_message,
                    "execution_time": session.execution_time,
                    "created_at": session.created_at.isoformat(),
                    "completed_at": session.completed_at.isoformat() if session.completed_at else None
                }
                for session in sessions
            ]
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get agent sessions: {str(e)}"
        )


@router.get("/agent-types")
def get_agent_types():
    """获取所有智能体类型"""
    return {
        "agent_types": {
            AgentType.CONFIG_ARCHITECT: "配置架构师",
            AgentType.STORY_BLUEPRINT: "故事蓝图",
            AgentType.CHARACTER: "角色分析",
            AgentType.WORLD_STATE: "世界状态",
            AgentType.ARC_OUTLINE: "弧线大纲",
            AgentType.SUMMARY: "章节摘要",
            AgentType.CONTENT: "内容生成",
            AgentType.ANALYSIS: "质量分析",
            AgentType.PLANNING: "规划评估",
            AgentType.IMPROVE: "内容改进"
        },
        "data_types": {
            DataType.NOVEL_CONFIG: "小说配置",
            DataType.STORY_BLUEPRINT: "故事蓝图",
            DataType.CHARACTER_PROFILE: "角色档案",
            DataType.CHARACTER_DEVELOPMENT: "角色发展",
            DataType.WORLD_STATE: "世界状态",
            DataType.LOCATION_INFO: "地点信息",
            DataType.ARC_OUTLINE: "弧线大纲",
            DataType.CHAPTER_SUMMARY: "章节摘要",
            DataType.CHAPTER_CONTENT: "章节内容",
            DataType.QUALITY_ANALYSIS: "质量分析",
            DataType.NEXT_STEPS: "下一步规划"
        },
        "session_types": {
            SessionType.INITIALIZATION: "初始化",
            SessionType.CHAPTER_CREATION: "章节创建",
            SessionType.CHARACTER_DEVELOPMENT: "角色发展",
            SessionType.WORLD_BUILDING: "世界构建",
            SessionType.STORY_PLANNING: "故事规划",
            SessionType.QUALITY_ANALYSIS: "质量分析",
            SessionType.CONTENT_IMPROVEMENT: "内容改进"
        }
    }


@router.get("/novels/{novel_id}/agent-data/{agent_type}")
def get_agent_data_by_type(
    novel_id: int,
    agent_type: str,
    db: Session = Depends(get_db)
):
    """获取特定智能体类型的所有数据"""
    try:
        # 验证小说是否存在
        novel = db.query(Novel).filter(Novel.id == novel_id).first()
        if not novel:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Novel not found"
            )
        
        agent_data_service = AgentDataService(db)
        agent_data_list = agent_data_service.get_agent_data(
            novel_id=novel_id,
            agent_type=agent_type
        )
        
        # 按数据类型组织数据
        organized_data = {}
        for data in agent_data_list:
            if data.data_type not in organized_data:
                organized_data[data.data_type] = {}
            
            key = data.data_key or "default"
            organized_data[data.data_type][key] = {
                "id": data.id,
                "content": data.content,
                "version": data.version,
                "created_at": data.created_at.isoformat(),
                "updated_at": data.updated_at.isoformat()
            }
        
        return {
            "novel_id": novel_id,
            "agent_type": agent_type,
            "data": organized_data
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get agent data by type: {str(e)}"
        )
