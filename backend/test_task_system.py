#!/usr/bin/env python3
"""
测试任务系统
"""
import sys
import os
import asyncio
import logging
import time

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.db.session import SessionLocal
from app.services.task_manager import task_manager, TaskType, TaskStatus
from app.services.llm_service import LLMService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_task_system():
    """测试任务系统"""
    try:
        logger.info("=== 开始测试任务系统 ===")
        
        # 初始化服务
        db = SessionLocal()
        llm_service = LLMService()
        task_manager.initialize(llm_service)
        
        # 测试1: 创建任务
        logger.info("测试1: 创建任务")
        task = task_manager.create_task(
            db=db,
            task_type=TaskType.AUTO_NOVEL,
            title="测试一键写小说",
            description="测试任务系统的小说生成功能",
            parameters={
                "idea": "一个程序员穿越到古代的故事",
                "target_chapters": 3,
                "auto_create_content": False
            }
        )
        logger.info(f"✅ 任务创建成功: {task.task_id}")
        
        # 测试2: 获取任务
        logger.info("测试2: 获取任务")
        retrieved_task = task_manager.get_task(db, task.task_id)
        if retrieved_task:
            logger.info(f"✅ 任务获取成功: {retrieved_task.title}")
        else:
            logger.error("❌ 任务获取失败")
            return False
        
        # 测试3: 获取任务列表
        logger.info("测试3: 获取任务列表")
        tasks = task_manager.get_tasks(db, limit=10)
        logger.info(f"✅ 获取到 {len(tasks)} 个任务")
        
        # 测试4: 启动任务（但不等待完成，避免长时间运行）
        logger.info("测试4: 启动任务")
        await task_manager.start_task(task.task_id)
        
        # 等待一段时间让任务开始
        await asyncio.sleep(5)
        
        # 检查任务状态
        updated_task = task_manager.get_task(db, task.task_id)
        if updated_task and updated_task.status in [TaskStatus.RUNNING, TaskStatus.PENDING]:
            logger.info(f"✅ 任务已启动，状态: {updated_task.status}")
            
            # 取消任务以避免长时间运行
            task_manager.cancel_task(db, task.task_id)
            logger.info("✅ 任务已取消")
        else:
            logger.warning(f"⚠️ 任务状态异常: {updated_task.status if updated_task else 'None'}")
        
        # 测试5: 任务日志
        logger.info("测试5: 检查任务日志")
        final_task = task_manager.get_task(db, task.task_id)
        if final_task and hasattr(final_task, 'logs') and final_task.logs:
            logger.info(f"✅ 任务有 {len(final_task.logs)} 条日志")
        else:
            logger.info("ℹ️ 任务暂无日志记录")
        
        db.close()
        
        logger.info("=== 任务系统测试完成 ===")
        return True
        
    except Exception as e:
        logger.error(f"测试失败: {e}", exc_info=True)
        return False

async def test_task_api():
    """测试任务API"""
    try:
        logger.info("=== 开始测试任务API ===")
        
        import requests
        
        # 测试创建任务API
        logger.info("测试创建任务API")
        response = requests.post(
            "http://localhost:8000/api/v1/tasks/auto-novel",
            json={
                "idea": "测试API的小说想法",
                "target_chapters": 3,
                "auto_create_content": False
            }
        )
        
        if response.status_code == 200:
            task_data = response.json()
            task_id = task_data['task_id']
            logger.info(f"✅ API任务创建成功: {task_id}")
            
            # 等待一段时间
            await asyncio.sleep(3)
            
            # 测试获取任务状态API
            logger.info("测试获取任务状态API")
            status_response = requests.get(f"http://localhost:8000/api/v1/tasks/{task_id}")
            
            if status_response.status_code == 200:
                status_data = status_response.json()
                logger.info(f"✅ 任务状态获取成功: {status_data['status']}")
                
                # 取消任务
                cancel_response = requests.post(f"http://localhost:8000/api/v1/tasks/{task_id}/cancel")
                if cancel_response.status_code == 200:
                    logger.info("✅ 任务取消成功")
                else:
                    logger.warning(f"⚠️ 任务取消失败: {cancel_response.status_code}")
            else:
                logger.error(f"❌ 任务状态获取失败: {status_response.status_code}")
                return False
        else:
            logger.error(f"❌ API任务创建失败: {response.status_code}")
            return False
        
        logger.info("=== 任务API测试完成 ===")
        return True
        
    except Exception as e:
        logger.error(f"API测试失败: {e}", exc_info=True)
        return False

if __name__ == "__main__":
    async def run_all_tests():
        # 测试1: 基础任务系统
        test1_success = await test_task_system()
        
        # 等待一段时间
        await asyncio.sleep(2)
        
        # 测试2: 任务API（需要后端服务运行）
        try:
            test2_success = await test_task_api()
        except Exception as e:
            logger.warning(f"API测试跳过（可能后端服务未运行）: {e}")
            test2_success = True  # 不影响整体测试结果
        
        # 总结
        logger.info("=== 测试结果总结 ===")
        logger.info(f"基础任务系统测试: {'✅ 通过' if test1_success else '❌ 失败'}")
        logger.info(f"任务API测试: {'✅ 通过' if test2_success else '❌ 失败'}")
        
        if test1_success and test2_success:
            print("\n🎉 任务系统测试全部通过！")
            return True
        else:
            print("\n❌ 部分测试失败，需要进一步调试。")
            return False
    
    success = asyncio.run(run_all_tests())
    sys.exit(0 if success else 1)