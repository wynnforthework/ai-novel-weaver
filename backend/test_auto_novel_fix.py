#!/usr/bin/env python3
"""
测试修复后的自动小说生成功能
"""
import sys
import os
import asyncio
import logging

# 添加项目根目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from app.db.database import get_db
from app.services.llm_service import LLMService
from app.services.auto_novel_service import AutoNovelGenerationService

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def test_auto_novel_generation():
    """测试自动小说生成功能"""
    try:
        # 获取数据库会话
        db = next(get_db())
        
        # 初始化服务
        llm_service = LLMService()
        auto_novel_service = AutoNovelGenerationService(llm_service)
        
        logger.info("开始测试自动小说生成...")
        
        # 定义进度回调函数
        def progress_callback(step: int, message: str, stats=None):
            logger.info(f"进度更新: 步骤 {step} - {message}")
            if stats:
                logger.info(f"统计信息: {stats}")
        
        # 测试想法
        idea = "一个程序员意外穿越到古代，用现代编程思维解决古代问题的故事"
        
        logger.info(f"测试想法: {idea}")
        
        # 生成小说（只生成3章以节省时间和API调用）
        result = await auto_novel_service.generate_complete_novel(
            db=db,
            idea=idea,
            target_chapters=3,
            auto_create_content=False,  # 暂时不生成正文内容
            progress_callback=progress_callback
        )
        
        if result.get("success"):
            logger.info("✅ 自动小说生成测试成功!")
            logger.info(f"小说ID: {result.get('novel_id')}")
            logger.info(f"小说标题: {result.get('novel_title')}")
            logger.info(f"章节数: {result.get('total_chapters')}")
        else:
            logger.error("❌ 自动小说生成测试失败!")
            logger.error(f"错误: {result.get('error')}")
            logger.error(f"消息: {result.get('message')}")
        
        db.close()
        return result
        
    except Exception as e:
        logger.error(f"测试失败: {e}", exc_info=True)
        return {"success": False, "error": str(e)}

if __name__ == "__main__":
    result = asyncio.run(test_auto_novel_generation())
    if result.get("success"):
        print("\n🎉 测试通过！自动小说生成功能已修复。")
    else:
        print(f"\n❌ 测试失败: {result.get('error')}")