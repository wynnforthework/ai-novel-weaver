#!/usr/bin/env python3
"""
简单的任务系统测试
"""
import sys
import os
import logging

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.db.session import SessionLocal
from app.services.task_manager import task_manager, TaskType, TaskStatus
from app.services.llm_service import LLMService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_task_creation():
    """测试任务创建"""
    try:
        logger.info("测试任务创建...")
        
        # 初始化服务
        db = SessionLocal()
        llm_service = LLMService()
        task_manager.initialize(llm_service)
        
        # 创建任务
        task = task_manager.create_task(
            db=db,
            task_type=TaskType.AUTO_NOVEL,
            title="测试任务",
            description="这是一个测试任务",
            parameters={
                "idea": "测试想法",
                "target_chapters": 3,
                "auto_create_content": False
            }
        )
        
        logger.info(f"✅ 任务创建成功: {task.task_id}")
        logger.info(f"任务标题: {task.title}")
        logger.info(f"任务状态: {task.status}")
        
        # 获取任务
        retrieved_task = task_manager.get_task(db, task.task_id)
        if retrieved_task:
            logger.info(f"✅ 任务获取成功: {retrieved_task.title}")
        else:
            logger.error("❌ 任务获取失败")
            return False
        
        # 获取任务列表
        tasks = task_manager.get_tasks(db, limit=5)
        logger.info(f"✅ 获取到 {len(tasks)} 个任务")
        
        db.close()
        return True
        
    except Exception as e:
        logger.error(f"任务创建测试失败: {e}", exc_info=True)
        return False

if __name__ == "__main__":
    logger.info("=== 开始简单任务系统测试 ===")
    
    success = test_task_creation()
    
    if success:
        print("\n🎉 任务系统基础功能测试通过！")
        print("任务创建、获取和列表功能正常工作。")
    else:
        print("\n❌ 任务系统测试失败。")
    
    logger.info("测试完成")
    sys.exit(0 if success else 1)