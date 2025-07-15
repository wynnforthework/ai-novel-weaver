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

class TaskCompletionRequest(BaseModel):
    task_id: str

class StructureStatusResponse(BaseModel):
    novel_id: int
    novel_title: str
    overall_completion: float
    tasks: Dict[str, Any]
    missing_tasks: list
    recommendations: list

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