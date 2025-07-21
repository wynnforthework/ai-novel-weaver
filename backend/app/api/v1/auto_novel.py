"""
自动小说生成API端点
"""
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Dict, Any, Optional
from pydantic import BaseModel
import asyncio
import logging

from ...db.session import SessionLocal
from ...services.llm_service import LLMService
from ...services.auto_novel_service import AutoNovelGenerationService

logger = logging.getLogger(__name__)

router = APIRouter()

# Database dependency
def get_db():
    """
    Dependency to get a synchronous DB session for each request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 全局服务实例 - 延迟初始化
llm_service = None
auto_novel_service = None

def get_llm_service():
    """获取LLM服务实例，确保使用最新设置"""
    global llm_service
    from .llm_settings import get_current_llm_settings

    # 获取当前设置
    current_settings = get_current_llm_settings()

    logger.info(f"🔄 Getting LLM service with settings:")
    if current_settings:
        logger.info(f"   Current settings found: mode={current_settings.mode}, provider={current_settings.selected_provider}")
        logger.info(f"   Providers: {current_settings.providers}")
    else:
        logger.info(f"   No current settings found, will use defaults")

    # 总是重新创建服务实例以确保使用最新设置
    # 这样可以避免设置更新后服务实例没有同步的问题
    logger.info(f"   Creating fresh LLM service instance with latest settings")
    llm_service = LLMService(current_settings)

    logger.info(f"   Final LLM service config: base_url={llm_service.base_url}, model={llm_service.current_model}")
    return llm_service

def get_auto_novel_service():
    """获取自动小说生成服务实例"""
    global auto_novel_service
    llm_svc = get_llm_service()

    # 总是重新创建服务实例以确保使用最新的LLM服务
    logger.info(f"   Creating fresh AutoNovelGenerationService with latest LLM service")
    auto_novel_service = AutoNovelGenerationService(llm_svc)

    return auto_novel_service

class AutoNovelRequest(BaseModel):
    idea: str
    target_chapters: int = 50
    auto_create_content: bool = True
    title: Optional[str] = None

class AutoNovelResponse(BaseModel):
    success: bool
    task_id: Optional[str] = None
    novel_id: Optional[int] = None
    novel_title: Optional[str] = None
    total_chapters: Optional[int] = None
    txt_content: Optional[str] = None
    message: str
    error: Optional[str] = None

# 存储生成进度的全局字典
generation_progress = {}

# 存储时间统计信息
time_stats = {}

@router.post("/generate", response_model=AutoNovelResponse)
async def generate_auto_novel(
    request: AutoNovelRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    一键生成完整小说
    
    Args:
        request: 包含想法和生成配置的请求
        background_tasks: 后台任务管理器
        db: 数据库会话
    
    Returns:
        生成结果
    """
    try:
        logger.info(f"开始自动生成小说，想法: {request.idea}")
        
        # 验证输入
        if not request.idea or len(request.idea.strip()) < 5:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="想法太短，请提供至少5个字符的想法"
            )
        
        if request.target_chapters < 1 or request.target_chapters > 200:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="目标章节数必须在1-200之间"
            )
        
        # 生成唯一任务ID
        import uuid
        task_id = str(uuid.uuid4())
        
        # 初始化进度
        generation_progress[task_id] = {
            "step": 0,
            "message": "准备开始生成...",
            "completed": False,
            "result": None
        }
        
        # 创建进度回调函数
        def progress_callback(step: int, message: str, stats: Optional[dict] = None):
            progress_data = {
                "stage": "generating" if step < 100 else "completed",
                "message": message,
                "step": step,
                "completed": step >= 100,
                "result": None
            }

            # 添加统计信息
            if stats:
                progress_data.update({
                    "current_chapter": stats.get("current_chapter", 0),
                    "total_chapters": stats.get("total_chapters", 0),
                    "novel_id": stats.get("novel_id"),
                    "novel_title": stats.get("novel_title"),
                    "percentage": (stats.get("current_chapter", 0) / max(stats.get("total_chapters", 1), 1)) * 100
                })

            generation_progress[task_id] = progress_data
        
        # 启动后台任务
        background_tasks.add_task(
            generate_novel_background,
            task_id,
            db,
            request.idea,
            request.target_chapters,
            request.auto_create_content,
            progress_callback,
            request.title
        )
        
        return AutoNovelResponse(
            success=True,
            task_id=task_id,
            message=f"小说生成已开始，任务ID: {task_id}",
            novel_id=None,
            novel_title=None,
            total_chapters=None,
            txt_content=None
        )
        
    except HTTPException:
        raise
    except Exception as e:
        error_msg = f"启动自动生成失败: {str(e)}"
        logger.error(error_msg, exc_info=True)

        # 更新进度为失败状态
        if 'task_id' in locals():
            generation_progress[task_id] = {
                "stage": "failed",
                "message": error_msg,
                "completed": True,
                "error": str(e)
            }

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_msg
        )

async def generate_novel_background(
    task_id: str,
    db: Session,
    idea: str,
    target_chapters: int,
    auto_create_content: bool,
    progress_callback,
    title: Optional[str] = None
):
    """后台生成小说任务"""
    try:
        logger.info(f"开始后台生成任务: {task_id}")
        logger.info(f"参数: idea={idea[:50]}..., target_chapters={target_chapters}, title={title}")

        # 获取服务实例（确保使用最新设置）
        auto_novel_svc = get_auto_novel_service()

        # 执行完整的小说生成流程
        result = await auto_novel_svc.generate_complete_novel(
            db=db,
            idea=idea,
            target_chapters=target_chapters,
            auto_create_content=auto_create_content,
            progress_callback=progress_callback,
            title=title
        )
        
        # 更新最终结果
        generation_progress[task_id] = {
            "stage": "completed",
            "message": "生成完成！TXT文件已准备就绪",
            "step": 100,
            "completed": True,
            "result": result,
            "novel_id": result.get("novel_id") if result else None,
            "percentage": 100
        }
        
        logger.info(f"任务 {task_id} 完成")
        
    except Exception as e:
        logger.error(f"后台生成任务失败: {str(e)}", exc_info=True)
        generation_progress[task_id] = {
            "stage": "failed",
            "message": f"生成失败: {str(e)}",
            "step": -1,
            "completed": True,
            "result": {
                "success": False,
                "error": str(e),
                "message": "生成失败"
            }
        }

@router.get("/test")
async def test_service():
    """测试服务是否正常工作"""
    try:
        # 获取LLM服务实例（确保使用最新设置）
        llm_svc = get_llm_service()

        # 简单测试LLM服务 - generate_text不是异步方法
        test_result = llm_svc.generate_text(
            prompt="测试提示：请回复'服务正常'",
            max_tokens=10,
            temperature=0.1
        )
        return {
            "status": "success",
            "message": "服务正常",
            "llm_response": test_result
        }
    except Exception as e:
        logger.error(f"服务测试失败: {str(e)}", exc_info=True)
        return {
            "status": "error",
            "message": f"服务测试失败: {str(e)}"
        }

@router.get("/progress/{task_id}")
async def get_generation_progress(task_id: str):
    """
    获取生成进度
    
    Args:
        task_id: 任务ID
    
    Returns:
        进度信息
    """
    if task_id not in generation_progress:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在"
        )
    
    return generation_progress[task_id]

@router.post("/download/{novel_id}")
async def download_novel_txt(novel_id: int, db: Session = Depends(get_db)):
    """
    下载小说TXT文件
    
    Args:
        novel_id: 小说ID
        db: 数据库会话
    
    Returns:
        TXT文件内容
    """
    try:
        from ...crud.novel import get_novel
        
        novel = get_novel(db, novel_id)
        if not novel:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="小说不存在"
            )
        
        # 获取服务实例
        auto_novel_svc = get_auto_novel_service()

        # 生成TXT内容
        txt_content = await auto_novel_svc._generate_txt_export(db, novel)
        
        return {
            "success": True,
            "novel_title": novel.title,
            "txt_content": txt_content
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"下载小说失败: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"下载小说失败: {str(e)}"
        )

@router.delete("/progress/{task_id}")
async def clear_generation_progress(task_id: str):
    """
    清除生成进度记录
    
    Args:
        task_id: 任务ID
    
    Returns:
        清除结果
    """
    if task_id in generation_progress:
        del generation_progress[task_id]
        return {"success": True, "message": "进度记录已清除"}
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在"
        ) 