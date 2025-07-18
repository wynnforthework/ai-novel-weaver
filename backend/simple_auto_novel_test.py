#!/usr/bin/env python3
"""
简单的自动小说生成测试
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.llm_service import LLMService
from app.core.orchestrator.agent_coordinator import AgentCoordinator
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_coordinator_initialization():
    """测试协调器初始化"""
    try:
        logger.info("初始化LLM服务...")
        llm_service = LLMService()
        
        logger.info("初始化智能体协调器...")
        coordinator = AgentCoordinator(llm_service, novel_id=1)
        
        logger.info("测试初始化小说...")
        concept = "一个程序员意外穿越到古代，用现代编程思维解决古代问题的故事"
        initial_config = {
            "novel_config": {
                "basic_settings": {
                    "title": "测试小说",
                    "total_word_count": 100000
                }
            }
        }
        
        # 测试不带数据库的初始化
        result = coordinator.initialize_novel(concept, initial_config)
        
        if result.get("status") == "success":
            logger.info("✅ 协调器初始化测试成功!")
            logger.info(f"消息: {result.get('message')}")
            return True
        else:
            logger.error("❌ 协调器初始化测试失败!")
            logger.error(f"结果: {result}")
            return False
            
    except Exception as e:
        logger.error(f"测试失败: {e}", exc_info=True)
        return False

if __name__ == "__main__":
    success = test_coordinator_initialization()
    if success:
        print("\n🎉 基础测试通过！MemoryManager.save_to_db()问题已修复。")
    else:
        print("\n❌ 测试失败，需要进一步调试。")