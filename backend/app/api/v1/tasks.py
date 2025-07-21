"""
任务管理API端点
"""
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel

from ...db.session import SessionLocal
from ...db.models.task import Task, TaskStatus, TaskType
from ...services.task_manager import task_manager
from ...services.llm_service import LLMService

# 创建get_db函数
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

router = APIRouter()

# Pydantic模型
class TaskCreate(BaseModel):
    task_type: TaskType
    title: str
    description: str = ""
    parameters: dict = {}
    novel_id: Optional[int] = None
    priority: int = 0

class TaskResponse(BaseModel):
    task_id: str
    task_type: TaskType
    status: TaskStatus
    title: str
    description: str
    progress: int
    current_step: Optional[str]
    result: dict
    error_message: Optional[str]
    novel_id: Optional[int]
    created_at: str
    started_at: Optional[str]
    completed_at: Optional[str]
    
    class Config:
        from_attributes = True

class TaskListResponse(BaseModel):
    tasks: List[TaskResponse]
    total: int

class AutoNovelRequest(BaseModel):
    idea: str
    target_chapters: int = 50
    auto_create_content: bool = True
    novel_id: Optional[int] = None

# 依赖注入
def get_llm_service():
    from ...services.llm_service import get_llm_service_with_settings
    return get_llm_service_with_settings()

@router.post("/", response_model=TaskResponse)
async def create_task(
    task_data: TaskCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    llm_service: LLMService = Depends(get_llm_service)
):
    """创建新任务"""
    # 确保任务管理器已初始化
    if not task_manager.llm_service:
        task_manager.initialize(llm_service)
    
    # 创建任务
    task = task_manager.create_task(
        db=db,
        task_type=task_data.task_type,
        title=task_data.title,
        description=task_data.description,
        parameters=task_data.parameters,
        novel_id=task_data.novel_id,
        priority=task_data.priority
    )
    
    # 在后台启动任务
    background_tasks.add_task(task_manager.start_task, task.task_id)
    
    return TaskResponse(
        task_id=task.task_id,
        task_type=task.task_type,
        status=task.status,
        title=task.title,
        description=task.description,
        progress=task.progress,
        current_step=task.current_step,
        result=task.result,
        error_message=task.error_message,
        novel_id=task.novel_id,
        created_at=task.created_at.isoformat(),
        started_at=task.started_at.isoformat() if task.started_at else None,
        completed_at=task.completed_at.isoformat() if task.completed_at else None
    )

@router.get("/", response_model=TaskListResponse)
async def get_tasks(
    status: Optional[TaskStatus] = None,
    task_type: Optional[TaskType] = None,
    novel_id: Optional[int] = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """获取任务列表"""
    tasks = task_manager.get_tasks(
        db=db,
        status=status,
        task_type=task_type,
        novel_id=novel_id,
        limit=limit
    )
    
    task_responses = []
    for task in tasks:
        task_responses.append(TaskResponse(
            task_id=task.task_id,
            task_type=task.task_type,
            status=task.status,
            title=task.title,
            description=task.description,
            progress=task.progress,
            current_step=task.current_step,
            result=task.result,
            error_message=task.error_message,
            novel_id=task.novel_id,
            created_at=task.created_at.isoformat(),
            started_at=task.started_at.isoformat() if task.started_at else None,
            completed_at=task.completed_at.isoformat() if task.completed_at else None
        ))
    
    return TaskListResponse(
        tasks=task_responses,
        total=len(task_responses)
    )

@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: str,
    db: Session = Depends(get_db)
):
    """获取单个任务详情"""
    task = task_manager.get_task(db, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在"
        )
    
    return TaskResponse(
        task_id=task.task_id,
        task_type=task.task_type,
        status=task.status,
        title=task.title,
        description=task.description,
        progress=task.progress,
        current_step=task.current_step,
        result=task.result,
        error_message=task.error_message,
        novel_id=task.novel_id,
        created_at=task.created_at.isoformat(),
        started_at=task.started_at.isoformat() if task.started_at else None,
        completed_at=task.completed_at.isoformat() if task.completed_at else None
    )

@router.post("/{task_id}/cancel")
async def cancel_task(
    task_id: str,
    db: Session = Depends(get_db)
):
    """取消任务"""
    task = task_manager.get_task(db, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在"
        )
    
    if task.status not in [TaskStatus.PENDING, TaskStatus.RUNNING]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="只能取消等待中或运行中的任务"
        )
    
    task_manager.cancel_task(db, task_id)
    
    return {"message": "任务已取消"}

@router.delete("/{task_id}")
async def delete_task(
    task_id: str,
    db: Session = Depends(get_db)
):
    """删除任务"""
    task = task_manager.get_task(db, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在"
        )
    
    # 只能删除已完成、失败或已取消的任务
    if task.status in [TaskStatus.PENDING, TaskStatus.RUNNING]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能删除正在运行或等待中的任务，请先取消任务"
        )
    
    task_manager.delete_task(db, task_id)
    
    return {"message": "任务已删除"}

@router.post("/auto-novel", response_model=TaskResponse)
async def create_auto_novel_task(
    request: AutoNovelRequest,
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db),
    llm_service: LLMService = Depends(get_llm_service)
):
    """创建一键写小说任务（便捷接口）"""
    # 确保任务管理器已初始化
    if not task_manager.llm_service:
        task_manager.initialize(llm_service)
    
    # 创建任务
    task = task_manager.create_task(
        db=db,
        task_type=TaskType.AUTO_NOVEL,
        title=f"一键写小说: {request.idea[:50]}...",
        description=f"根据想法生成小说: {request.idea}",
        parameters={
            "idea": request.idea,
            "target_chapters": request.target_chapters,
            "auto_create_content": request.auto_create_content
        },
        novel_id=request.novel_id
    )
    
    # 在后台启动任务
    background_tasks.add_task(task_manager.start_task, task.task_id)
    
    return TaskResponse(
        task_id=task.task_id,
        task_type=task.task_type,
        status=task.status,
        title=task.title,
        description=task.description,
        progress=task.progress,
        current_step=task.current_step,
        result=task.result,
        error_message=task.error_message,
        novel_id=task.novel_id,
        created_at=task.created_at.isoformat(),
        started_at=task.started_at.isoformat() if task.started_at else None,
        completed_at=task.completed_at.isoformat() if task.completed_at else None
    )