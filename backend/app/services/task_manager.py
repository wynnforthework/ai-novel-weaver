"""
任务管理服务
负责任务的创建、执行、监控和状态管理
"""
import uuid
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from ..db.models.task import Task, TaskLog, TaskStatus, TaskType
from ..db.session import SessionLocal
from ..services.llm_service import LLMService

logger = logging.getLogger(__name__)

class TaskManager:
    """任务管理器"""
    
    def __init__(self):
        self.running_tasks: Dict[str, asyncio.Task] = {}
        self.task_callbacks: Dict[str, Callable] = {}
        self.llm_service = None
        
    def initialize(self, llm_service: LLMService):
        """初始化任务管理器"""
        self.llm_service = llm_service
        logger.info("TaskManager initialized")
        
    def create_task(
        self,
        db: Session,
        task_type: TaskType,
        title: str,
        description: str = "",
        parameters: Dict[str, Any] = None,
        novel_id: Optional[int] = None,
        user_id: Optional[str] = None,
        priority: int = 0
    ) -> Task:
        """创建新任务"""
        task_id = str(uuid.uuid4())
        
        task = Task(
            task_id=task_id,
            task_type=task_type,
            title=title,
            description=description,
            parameters=parameters or {},
            novel_id=novel_id,
            user_id=user_id,
            priority=priority,
            status=TaskStatus.PENDING
        )
        
        db.add(task)
        db.commit()
        db.refresh(task)
        
        self.log_task(db, task_id, "INFO", f"任务已创建: {title}")
        logger.info(f"Created task {task_id}: {title}")
        
        return task
    
    def get_task(self, db: Session, task_id: str) -> Optional[Task]:
        """获取任务"""
        return db.query(Task).filter(Task.task_id == task_id).first()
    
    def get_tasks(
        self,
        db: Session,
        status: Optional[TaskStatus] = None,
        task_type: Optional[TaskType] = None,
        novel_id: Optional[int] = None,
        limit: int = 50
    ) -> List[Task]:
        """获取任务列表"""
        query = db.query(Task)
        
        if status:
            query = query.filter(Task.status == status)
        if task_type:
            query = query.filter(Task.task_type == task_type)
        if novel_id:
            query = query.filter(Task.novel_id == novel_id)
            
        return query.order_by(Task.created_at.desc()).limit(limit).all()
    
    def update_task_status(
        self,
        db: Session,
        task_id: str,
        status: TaskStatus,
        progress: Optional[int] = None,
        current_step: Optional[str] = None,
        result: Optional[Dict[str, Any]] = None,
        error_message: Optional[str] = None,
        novel_id: Optional[int] = None
    ):
        """更新任务状态"""
        task = self.get_task(db, task_id)
        if not task:
            logger.error(f"Task {task_id} not found")
            return
            
        task.status = status
        if progress is not None:
            task.progress = progress
        if current_step:
            task.current_step = current_step
        if result:
            task.result = result
        if error_message:
            task.error_message = error_message
        if novel_id:
            task.novel_id = novel_id
            
        # 更新时间戳
        if status == TaskStatus.RUNNING and not task.started_at:
            task.started_at = datetime.utcnow()
        elif status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]:
            task.completed_at = datetime.utcnow()
            
        db.commit()
        
        # 记录日志
        log_level = "ERROR" if status == TaskStatus.FAILED else "INFO"
        message = f"任务状态更新: {status.value}"
        if current_step:
            message += f" - {current_step}"
        self.log_task(db, task_id, log_level, message)
    
    def log_task(
        self,
        db: Session,
        task_id: str,
        level: str,
        message: str,
        details: Dict[str, Any] = None
    ):
        """记录任务日志"""
        log = TaskLog(
            task_id=task_id,
            level=level,
            message=message,
            details=details or {}
        )
        db.add(log)
        db.commit()
    
    async def start_task(self, task_id: str):
        """启动任务执行"""
        if task_id in self.running_tasks:
            logger.warning(f"Task {task_id} is already running")
            return
            
        db = SessionLocal()
        try:
            task = self.get_task(db, task_id)
            if not task:
                logger.error(f"Task {task_id} not found")
                return
                
            if task.status != TaskStatus.PENDING:
                logger.warning(f"Task {task_id} is not in PENDING status")
                return
            
            # 更新状态为运行中
            self.update_task_status(db, task_id, TaskStatus.RUNNING, 0, "任务开始执行")
            
            # 创建异步任务
            async_task = asyncio.create_task(self._execute_task(task_id))
            self.running_tasks[task_id] = async_task
            
            logger.info(f"Started task {task_id}")
            
        finally:
            db.close()
    
    async def _execute_task(self, task_id: str):
        """执行任务的内部方法"""
        db = SessionLocal()
        try:
            task = self.get_task(db, task_id)
            if not task:
                return
                
            # 根据任务类型执行不同的逻辑
            if task.task_type == TaskType.AUTO_NOVEL:
                await self._execute_auto_novel_task(db, task)
            elif task.task_type == TaskType.CHAPTER_GENERATION:
                await self._execute_chapter_generation_task(db, task)
            elif task.task_type == TaskType.VISUALIZATION:
                await self._execute_visualization_task(db, task)
            else:
                raise NotImplementedError(f"Task type {task.task_type} not implemented")
                
        except Exception as e:
            logger.error(f"Task {task_id} failed: {e}", exc_info=True)
            self.update_task_status(
                db, task_id, TaskStatus.FAILED, 
                error_message=str(e)
            )
        finally:
            # 清理运行中的任务
            if task_id in self.running_tasks:
                del self.running_tasks[task_id]
            db.close()
    
    async def _execute_auto_novel_task(self, db: Session, task: Task):
        """执行一键写小说任务"""
        from ..services.auto_novel_service import AutoNovelGenerationService
        
        logger.info(f"🚀 开始执行一键写小说任务: {task.task_id}")
        logger.info(f"📋 任务参数: {task.parameters}")
        
        # 创建进度回调函数
        def progress_callback(step: int, message: str, stats: Dict = None):
            # 基于章节数计算进度
            total_chapters = target_chapters
            current_chapter = step

            # 如果stats中有更准确的信息，使用stats中的数据
            if stats:
                total_chapters = stats.get('total_chapters', target_chapters)
                current_chapter = stats.get('current_chapter', step)

            # 计算进度百分比
            progress = min(int((current_chapter / total_chapters) * 100), 100) if total_chapters > 0 else 0

            logger.info(f"📊 任务进度更新 - 章节{current_chapter}/{total_chapters} ({progress}%): {message}")
            if stats:
                logger.info(f"📈 进度统计: {stats}")

            try:
                # 将章节信息传递给前端
                enhanced_stats = stats or {}
                enhanced_stats['current_chapter'] = current_chapter
                enhanced_stats['total_chapters'] = total_chapters

                self.update_task_status(
                    db, task.task_id, TaskStatus.RUNNING,
                    progress, message, enhanced_stats
                )
            except Exception as e:
                logger.error(f"❌ 更新任务状态失败: {e}")
        
        try:
            # 获取任务参数
            params = task.parameters
            idea = params.get('idea', '')
            target_chapters = params.get('target_chapters', 50)
            auto_create_content = params.get('auto_create_content', True)
            
            logger.info(f"📝 想法: {idea}")
            logger.info(f"📊 目标章节数: {target_chapters}")
            logger.info(f"✍️ 自动创建内容: {auto_create_content}")
            
            # 执行小说生成
            auto_novel_service = AutoNovelGenerationService(self.llm_service)
            result = await auto_novel_service.generate_complete_novel(
                db=db,
                idea=idea,
                target_chapters=target_chapters,
                auto_create_content=auto_create_content,
                progress_callback=progress_callback
            )
            
            logger.info(f"📋 小说生成结果: {result}")
            
            # 更新任务结果
            if result.get('success'):
                logger.info(f"✅ 任务完成: {task.task_id}")
                # 更新任务的novel_id
                novel_id = result.get('novel_id')
                if novel_id:
                    logger.info(f"📝 更新任务novel_id: {novel_id}")
                
                self.update_task_status(
                    db, task.task_id, TaskStatus.COMPLETED, 
                    100, "小说生成完成", result, novel_id=novel_id
                )
            else:
                logger.error(f"❌ 任务失败: {result.get('error', '未知错误')}")
                self.update_task_status(
                    db, task.task_id, TaskStatus.FAILED,
                    error_message=result.get('error', '未知错误')
                )
                
        except Exception as e:
            logger.error(f"❌ 任务执行异常: {str(e)}", exc_info=True)
            self.update_task_status(
                db, task.task_id, TaskStatus.FAILED,
                error_message=str(e)
            )
            raise
    
    async def _execute_chapter_generation_task(self, db: Session, task: Task):
        """执行章节生成任务"""
        # TODO: 实现章节生成逻辑
        self.update_task_status(
            db, task.task_id, TaskStatus.COMPLETED,
            100, "章节生成完成"
        )
    
    async def _execute_visualization_task(self, db: Session, task: Task):
        """执行可视化任务"""
        # TODO: 实现可视化生成逻辑
        self.update_task_status(
            db, task.task_id, TaskStatus.COMPLETED,
            100, "可视化生成完成"
        )
    
    def cancel_task(self, db: Session, task_id: str):
        """取消任务"""
        # 取消运行中的异步任务
        if task_id in self.running_tasks:
            self.running_tasks[task_id].cancel()
            del self.running_tasks[task_id]
        
        # 更新数据库状态
        self.update_task_status(db, task_id, TaskStatus.CANCELLED)
        logger.info(f"Cancelled task {task_id}")
    
    def delete_task(self, db: Session, task_id: str):
        """删除任务"""
        task = self.get_task(db, task_id)
        if not task:
            logger.error(f"Task {task_id} not found")
            return
        
        # 删除相关的任务日志
        db.query(TaskLog).filter(TaskLog.task_id == task_id).delete()
        
        # 删除任务
        db.delete(task)
        db.commit()
        
        logger.info(f"Deleted task {task_id}")
    
    def cleanup_old_tasks(self, db: Session, days: int = 7):
        """清理旧任务"""
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        old_tasks = db.query(Task).filter(
            and_(
                Task.created_at < cutoff_date,
                or_(
                    Task.status == TaskStatus.COMPLETED,
                    Task.status == TaskStatus.FAILED,
                    Task.status == TaskStatus.CANCELLED
                )
            )
        ).all()
        
        for task in old_tasks:
            db.delete(task)
        
        db.commit()
        logger.info(f"Cleaned up {len(old_tasks)} old tasks")

# 全局任务管理器实例
task_manager = TaskManager()