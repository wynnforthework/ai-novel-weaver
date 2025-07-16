"""
小说结构API端点
提供小说结构检查和补全功能
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, asc
from typing import Dict, List, Any, Optional
from ...db.session import get_db
from ...db.models.novel import Novel, Volume, Arc, Chapter
from ...crud.novel import get_novel
from ...services.novel_structure_service import NovelStructureService
from ...services.llm_service import LLMService
from ...core.config_manager import get_config_manager
from pydantic import BaseModel

# 获取配置管理器
_config_manager = get_config_manager()

router = APIRouter()

class NovelRequest(BaseModel):
    title: str
    high_level_concept: str
    config: Optional[Dict[str, Any]] = None

class NovelResponse(BaseModel):
    id: int
    title: str
    high_level_concept: str
    config: Dict[str, Any]
    volumes: List[Dict[str, Any]]

class TaskResponse(BaseModel):
    task_id: str
    name: str
    status: str
    error: Optional[str] = None

class NovelStructureResponse(BaseModel):
    novel: NovelResponse
    tasks: List[TaskResponse]

class NovelConfigUpdateRequest(BaseModel):
    target_word_count: int
    word_count_min: int
    language: str
    chapters_per_arc: int

@router.get("/novels/{novel_id}/structure")
async def get_novel_structure(
    novel_id: int,
    db: Session = Depends(get_db)
):
    """获取小说结构"""
    try:
        novel = get_novel(db, novel_id)
        if not novel:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Novel not found"
            )
        
        # 获取小说结构服务
        llm_service = LLMService()
        structure_service = NovelStructureService(llm_service)
        
        # 获取任务状态
        tasks = await structure_service.get_structure_tasks_status(db, novel)
        
        # 构建响应
        novel_dict = {
            "id": novel.id,
            "title": novel.title,
            "high_level_concept": novel.high_level_concept,
            "config": novel.config or {},
            "volumes": [
                {
                    "id": vol.id,
                    "title": vol.title,
                    "summary": vol.summary,
                    "blueprint": vol.blueprint,
                    "order": vol.order if hasattr(vol, 'order') else 0,
                    "arcs": [
                        {
                            "id": arc.id,
                            "title": arc.title,
                            "summary": arc.summary,
                            "order": arc.order if hasattr(arc, 'order') else 0,
                            "chapters": [
                                {
                                    "id": ch.id,
                                    "title": ch.title,
                                    "summary": ch.summary,
                                    "content": ch.content,
                                    "order": ch.order if hasattr(ch, 'order') else 0
                                }
                                for ch in arc.chapters
                            ]
                        }
                        for arc in vol.arcs
                    ]
                }
                for vol in novel.volumes
            ]
        }
        
        return NovelStructureResponse(
            novel=NovelResponse(**novel_dict),
            tasks=[TaskResponse(task_id=t.task_id, name=t.name, status=t.status, error=t.error) for t in tasks]
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get novel structure: {str(e)}"
        )

@router.post("/novels/{novel_id}/structure/complete")
async def complete_novel_structure(
    novel_id: int,
    db: Session = Depends(get_db)
):
    """完成小说结构任务"""
    try:
        novel = get_novel(db, novel_id)
        if not novel:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Novel not found"
            )
        
        # 获取小说结构服务
        llm_service = LLMService()
        structure_service = NovelStructureService(llm_service)
        
        # 完成结构任务
        await structure_service.complete_structure_tasks(db, novel)
        
        return {"message": "Novel structure completed successfully"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to complete novel structure: {str(e)}"
        )

@router.get("/novels/{novel_id}/config")
def get_novel_config(
    novel_id: int,
    db: Session = Depends(get_db)
):
    """获取小说配置（目标字数、每章字数范围等）"""
    try:
        novel = db.query(Novel).filter(Novel.id == novel_id).first()
        if not novel:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Novel not found"
            )
        
        # 返回配置，确保包含所有必需的默认值
        config = novel.config or {}
        
        # 使用集中化配置管理器的默认配置
        default_config = _config_manager.get_default_novel_config()
        
        # 合并默认配置和实际配置
        final_config = {**default_config, **config}
        
        return {"config": final_config}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get config: {str(e)}"
        )

@router.put("/novels/{novel_id}/config")
def update_novel_config(
    novel_id: int,
    request: NovelConfigUpdateRequest,
    db: Session = Depends(get_db)
):
    """更新小说配置（目标字数、每章字数范围等）"""
    try:
        novel = db.query(Novel).filter(Novel.id == novel_id).first()
        if not novel:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Novel not found"
            )
        
        # 更新配置
        config = novel.config or {}
        config.update({
            "target_word_count": request.target_word_count,
            "word_count_min": request.word_count_min,
            "language": request.language,
            "chapters_per_arc": request.chapters_per_arc
        })
        
        novel.config = config
        # 标记配置字段已修改
        from sqlalchemy.orm.attributes import flag_modified
        flag_modified(novel, 'config')
        db.commit()
        
        return {"message": "Novel config updated successfully", "config": config}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update config: {str(e)}"
        )

@router.get("/novels/{novel_id}/auto-generation-readiness")
def check_auto_generation_readiness(
    novel_id: int,
    db: Session = Depends(get_db)
):
    """检查小说是否准备好进行自动生成"""
    try:
        novel = db.query(Novel).filter(Novel.id == novel_id).first()
        if not novel:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Novel not found"
            )
        
        # 检查小说是否有基本的结构
        has_volumes = len(novel.volumes) > 0
        has_arcs = any(len(volume.arcs) > 0 for volume in novel.volumes)
        
        # 检查是否有全局大纲
        config = novel.config or {}
        has_global_outline = bool(config.get('global_outline', '').strip())
        
        # 检查是否有主要情节
        has_main_plot = bool(config.get('main_plot', '').strip())
        
        # 检查是否有关键角色
        has_key_characters = bool(config.get('key_characters', '').strip())
        
        # 检查是否有世界设定
        has_world_setting = bool(config.get('world_setting', '').strip())
        
        # 如果所有基本元素都存在，则认为准备好进行自动生成
        ready = (has_volumes and has_arcs and has_global_outline and 
                has_main_plot and has_key_characters and has_world_setting)
        
        return {
            "ready": ready,
            "checks": {
                "has_volumes": has_volumes,
                "has_arcs": has_arcs,
                "has_global_outline": has_global_outline,
                "has_main_plot": has_main_plot,
                "has_key_characters": has_key_characters,
                "has_world_setting": has_world_setting
            },
            "missing_elements": [] if ready else [
                "volumes" if not has_volumes else None,
                "arcs" if not has_arcs else None,
                "global_outline" if not has_global_outline else None,
                "main_plot" if not has_main_plot else None,
                "key_characters" if not has_key_characters else None,
                "world_setting" if not has_world_setting else None
            ]
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to check auto generation readiness: {str(e)}"
        ) 