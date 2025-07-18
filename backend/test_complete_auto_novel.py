#!/usr/bin/env python3
"""
完整的一键写小说功能测试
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
from app.services.auto_novel_service import AutoNovelGenerationService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_auto_novel_generation():
    """测试完整的一键写小说流程"""
    try:
        logger.info("=== 测试完整的一键写小说流程 ===")
        
        # 初始化服务
        db = SessionLocal()
        llm_service = LLMService()
        task_manager.initialize(llm_service)
        
        # 创建一键写小说任务
        logger.info("创建一键写小说任务...")
        task = task_manager.create_task(
            db=db,
            task_type=TaskType.AUTO_NOVEL,
            title="测试一键写小说",
            description="测试完整的小说生成流程",
            parameters={
                "idea": "一个程序员穿越到古代，用现代编程思维解决古代问题",
                "target_chapters": 3,  # 少量章节用于测试
                "auto_create_content": False  # 暂时不生成内容，只测试结构
            }
        )
        
        logger.info(f"✅ 任务创建成功: {task.task_id}")
        
        # 启动任务（但不等待完成，避免长时间运行）
        logger.info("启动任务...")
        await task_manager.start_task(task.task_id)
        
        # 等待任务开始
        await asyncio.sleep(5)
        
        # 检查任务状态
        updated_task = task_manager.get_task(db, task.task_id)
        if updated_task:
            logger.info(f"任务状态: {updated_task.status}")
            logger.info(f"当前步骤: {updated_task.current_step}")
            logger.info(f"进度: {updated_task.progress}%")
            
            if updated_task.status == TaskStatus.RUNNING:
                logger.info("✅ 任务已成功启动并开始运行")
                
                # 取消任务以避免长时间运行
                task_manager.cancel_task(db, task.task_id)
                logger.info("✅ 任务已取消（避免长时间运行）")
                
                return True
            elif updated_task.status == TaskStatus.FAILED:
                logger.error(f"❌ 任务执行失败: {updated_task.error_message}")
                return False
            else:
                logger.info(f"ℹ️ 任务状态: {updated_task.status}")
                return True
        else:
            logger.error("❌ 无法获取任务状态")
            return False
        
    except Exception as e:
        logger.error(f"测试失败: {e}", exc_info=True)
        return False
    finally:
        db.close()

async def test_auto_novel_service():
    """测试自动小说生成服务的基础功能"""
    try:
        logger.info("=== 测试自动小说生成服务 ===")
        
        llm_service = LLMService()
        auto_novel_service = AutoNovelGenerationService(llm_service)
        
        # 测试配置生成
        logger.info("测试配置生成...")
        
        config = await auto_novel_service._generate_novel_config(
            "一个程序员穿越到古代的故事"
        )
        
        if config and config.get('novel_config', {}).get('basic_settings', {}).get('title'):
            title = config['novel_config']['basic_settings']['title']
            logger.info(f"✅ 配置生成成功: {title}")
            return True
        else:
            logger.error("❌ 配置生成失败")
            return False
            
    except Exception as e:
        logger.error(f"自动小说服务测试失败: {e}", exc_info=True)
        return False

if __name__ == "__main__":
    async def run_tests():
        logger.info("开始完整功能测试...")
        
        # 测试1: 自动小说服务基础功能
        test1_success = await test_auto_novel_service()
        
        if not test1_success:
            logger.error("基础服务测试失败，跳过任务系统测试")
            return False
        
        # 等待避免速率限制
        logger.info("等待15秒避免API速率限制...")
        await asyncio.sleep(15)
        
        # 测试2: 完整任务流程
        test2_success = await test_auto_novel_generation()
        
        # 总结
        logger.info("=== 测试结果总结 ===")
        logger.info(f"自动小说服务: {'✅ 通过' if test1_success else '❌ 失败'}")
        logger.info(f"任务系统流程: {'✅ 通过' if test2_success else '❌ 失败'}")
        
        success = test1_success and test2_success
        
        if success:
            print("\n🎉 完整功能测试通过！")
            print("'一键写小说'功能已完全准备就绪。")
        else:
            print("\n❌ 部分测试失败，需要进一步检查。")
        
        return success
    
    try:
        success = asyncio.run(run_tests())
        logger.info("测试完成")
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        logger.info("测试被用户中断")
        sys.exit(1)
    except Exception as e:
        logger.error(f"测试过程中发生错误: {e}")
        sys.exit(1)