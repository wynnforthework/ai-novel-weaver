#!/usr/bin/env python3
"""
测试配置解析修复
"""
import sys
import os
import asyncio
import logging

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.llm_service import LLMService
from app.services.auto_novel_service import AutoNovelGenerationService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_config_generation():
    """测试配置生成"""
    try:
        logger.info("初始化服务...")
        llm_service = LLMService()
        auto_novel_service = AutoNovelGenerationService(llm_service)
        
        logger.info("测试配置生成...")
        idea = "一个程序员意外穿越到古代，用现代编程思维解决古代问题的故事"
        
        # 测试配置生成
        config = await auto_novel_service._generate_novel_config(idea)
        
        if config and config.get('novel_config', {}).get('basic_settings', {}).get('title'):
            logger.info("✅ 配置生成测试成功!")
            logger.info(f"生成的标题: {config['novel_config']['basic_settings']['title']}")
            return True
        else:
            logger.error("❌ 配置生成测试失败!")
            logger.error(f"配置内容: {config}")
            return False
            
    except Exception as e:
        logger.error(f"配置生成失败: {e}")
        # 检查是否是我们期望的错误（配置解析失败时终止）
        if "配置JSON解析失败" in str(e) or "配置解析失败" in str(e):
            logger.info("✅ 配置解析失败时正确终止了流程（符合预期）")
            return True
        else:
            logger.error(f"意外的错误: {e}")
            return False

if __name__ == "__main__":
    success = asyncio.run(test_config_generation())
    if success:
        print("\n🎉 配置解析修复测试通过！")
    else:
        print("\n❌ 配置解析修复测试失败。")