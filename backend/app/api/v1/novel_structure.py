"""
小说结构API端点
提供小说结构检查和补全功能
"""
from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel

from ...db.session import SessionLocal
from ...services.llm_service import LLMService
from ...services.novel_structure_service import NovelStructureService
from ...db.models.novel import Novel
from ...crud import novel as novel_crud

router = APIRouter()

# --- Unified Dependency Injection ---
def get_db():
    """
    Dependency to get a synchronous DB session for each request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Request/Response Models ---
class TaskCompletionRequest(BaseModel):
    task_id: str

class StructureStatusResponse(BaseModel):
    novel_id: int
    novel_title: str
    overall_completion: float
    tasks: Dict[str, Any]
    missing_tasks: list
    recommendations: list

class NovelConfigUpdateRequest(BaseModel):
    target_word_count: int
    word_count_min: int
    word_count_max: int
    language: str = "Chinese"
    chapters_per_arc: int = 5

class OutlineUpdateRequest(BaseModel):
    outline_type: str  # "global", "volume", "arc"
    target_id: int | None = None  # volume_id or arc_id
    content: str

class AutoGenerateRequest(BaseModel):
    target_word_count: int
    chapters_per_arc: int = 5
    force_regenerate: bool = False

# --- API Endpoints ---

@router.get("/novels/{novel_id}/status", response_model=StructureStatusResponse)
def get_novel_structure_status(
    novel_id: int,
    db: Session = Depends(get_db)
):
    """获取小说结构完整性状态"""
    try:
        llm_service = LLMService()
        structure_service = NovelStructureService(llm_service)
        
        structure_status = structure_service.check_novel_structure(db, novel_id)
        
        if "error" in structure_status:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=structure_status["error"]
            )
        
        return StructureStatusResponse(**structure_status)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to check novel structure: {str(e)}"
        )

@router.post("/novels/{novel_id}/complete-task")
async def complete_structure_task(
    novel_id: int,
    request: TaskCompletionRequest,
    db: Session = Depends(get_db)
):
    """完成缺失的结构化任务"""
    try:
        llm_service = LLMService()
        structure_service = NovelStructureService(llm_service)
        
        result = await structure_service.complete_missing_task(
            db, novel_id, request.task_id
        )
        
        if "error" in result:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result["error"]
            )
        
        return {"message": "Task completed successfully", "result": result}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to complete task: {str(e)}"
        )

@router.get("/novels/{novel_id}/auto-generation-readiness")
def check_auto_generation_readiness(
    novel_id: int,
    db: Session = Depends(get_db)
):
    """检查小说是否准备好进行自动生成"""
    try:
        llm_service = LLMService()
        structure_service = NovelStructureService(llm_service)
        
        readiness = structure_service.get_structure_readiness_for_auto_generation(
            db, novel_id
        )
        
        return readiness
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to check readiness: {str(e)}"
        )

@router.get("/novels/{novel_id}/tasks")
def get_structure_tasks(
    novel_id: int,
    db: Session = Depends(get_db)
):
    """获取所有结构化任务的定义"""
    try:
        llm_service = LLMService()
        structure_service = NovelStructureService(llm_service)
        
        tasks = []
        for task in structure_service.structure_tasks:
            tasks.append({
                "task_id": task.task_id,
                "name": task.name,
                "description": task.description,
                "required_fields": task.required_fields
            })
        
        return {"tasks": tasks}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get tasks: {str(e)}"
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
        
        # 确保所有必需字段都有默认值
        default_config = {
            "language": "Chinese",
            "word_count_min": 1000,
            "word_count_max": 10000,
            "target_word_count": 1000000,
            "chapters_per_arc": 10
        }
        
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
            "word_count_max": request.word_count_max,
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

@router.put("/novels/{novel_id}/outline")
def update_outline(
    novel_id: int,
    request: OutlineUpdateRequest,
    db: Session = Depends(get_db)
):
    """更新大纲内容（全书大纲、分卷大纲、情节段大纲）"""
    try:
        novel = db.query(Novel).filter(Novel.id == novel_id).first()
        if not novel:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Novel not found"
            )
        
        if request.outline_type == "global":
            # 更新全书大纲
            config = novel.config or {}
            config["global_outline"] = request.content
            novel.config = config
            # 标记配置字段已修改
            from sqlalchemy.orm.attributes import flag_modified
            flag_modified(novel, 'config')
            
        elif request.outline_type == "volume":
            # 更新分卷大纲
            from ...db.models.novel import Volume
            volume = db.query(Volume).filter(
                Volume.id == request.target_id,
                Volume.novel_id == novel_id
            ).first()
            if not volume:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Volume not found"
                )
            volume.blueprint = request.content
            
        elif request.outline_type == "arc":
            # 更新情节段大纲
            from ...db.models.novel import Arc
            arc = db.query(Arc).filter(Arc.id == request.target_id).first()
            if not arc:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Arc not found"
                )
            # 确保arc属于指定的novel
            if arc.volume.novel_id != novel_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Arc does not belong to this novel"
                )
            arc.summary = request.content
            
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid outline_type"
            )
        
        db.commit()
        return {"message": "Outline updated successfully"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update outline: {str(e)}"
        )

@router.post("/novels/{novel_id}/auto-generate")
async def auto_generate_structure(
    novel_id: int,
    request: AutoGenerateRequest,
    db: Session = Depends(get_db)
):
    """根据目标字数自动生成完整的小说结构"""
    try:
        from ...services.llm_service import get_llm_service_with_settings
        llm_service = get_llm_service_with_settings()
        structure_service = NovelStructureService(llm_service)
        
        result = await structure_service.auto_generate_complete_structure(
            db, novel_id, request.target_word_count, 
            request.chapters_per_arc, request.force_regenerate
        )
        
        if "error" in result:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result["error"]
            )
        
        return {"message": "Structure generated successfully", "result": result}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to auto-generate structure: {str(e)}"
        )

@router.get("/novels/{novel_id}/structure-overview")
def get_structure_overview(
    novel_id: int,
    db: Session = Depends(get_db)
):
    """获取小说完整结构概览"""
    try:
        novel = novel_crud.get_novel(db, novel_id)
        if not novel:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Novel not found"
            )
        
        # 计算统计信息
        total_chapters = sum(len(arc.chapters) for volume in novel.volumes for arc in volume.arcs)
        completed_chapters = sum(
            1 for volume in novel.volumes 
            for arc in volume.arcs 
            for chapter in arc.chapters 
            if chapter.content and chapter.content.strip()
        )
        total_words = sum(
            len(chapter.content) for volume in novel.volumes 
            for arc in volume.arcs 
            for chapter in arc.chapters 
            if chapter.content
        )
        
        structure_overview = {
            "novel_id": novel_id,
            "novel_title": novel.title,
            "concept": novel.high_level_concept,
            "config": novel.config,
            "statistics": {
                "total_volumes": len(novel.volumes),
                "total_arcs": sum(len(volume.arcs) for volume in novel.volumes),
                "total_chapters": total_chapters,
                "completed_chapters": completed_chapters,
                "total_words": total_words,
                "completion_rate": (completed_chapters / total_chapters * 100) if total_chapters > 0 else 0
            },
            "volumes": [
                {
                    "id": volume.id,
                    "title": volume.title,
                    "blueprint": volume.blueprint,
                    "arcs": [
                        {
                            "id": arc.id,
                            "title": arc.title,
                            "summary": arc.summary,
                            "chapters": [
                                {
                                    "id": chapter.id,
                                    "title": chapter.title,
                                    "summary": chapter.summary,
                                    "word_count": len(chapter.content) if chapter.content else 0,
                                    "has_content": bool(chapter.content and chapter.content.strip())
                                }
                                for chapter in arc.chapters
                            ]
                        }
                        for arc in volume.arcs
                    ]
                }
                for volume in novel.volumes
            ]
        }
        
        return structure_overview
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get structure overview: {str(e)}"
        ) 