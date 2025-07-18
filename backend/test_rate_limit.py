#!/usr/bin/env python3
"""
测试Moonshot API的速率限制
"""
import sys
import os
import time
import logging

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.llm_service import LLMService, TaskType

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_rate_limit():
    """测试速率限制处理"""
    try:
        # 初始化LLM服务
        llm_service = LLMService()
        logger.info("LLM服务初始化成功")
        
        # 测试多次连续请求
        test_prompts = [
            "写一句关于春天的诗",
            "描述一个美丽的日落",
            "创作一个简短的故事开头",
            "写一段关于友谊的话"
        ]
        
        logger.info("开始测试速率限制处理...")
        
        for i, prompt in enumerate(test_prompts, 1):
            logger.info(f"\\n=== 测试请求 {i} ===")
            logger.info(f"提示: {prompt}")
            
            start_time = time.time()
            result = llm_service.generate_text(
                prompt=prompt,
                task_type=TaskType.CREATIVE_WRITING,
                max_tokens=50
            )
            end_time = time.time()
            
            logger.info(f"响应时间: {end_time - start_time:.2f}秒")
            logger.info(f"结果: {result[:100]}...")
            
            # 如果遇到速率限制错误，停止测试
            if "rate limit" in result.lower():
                logger.warning("遇到速率限制，停止测试")
                break
                
            # 在请求之间添加短暂延迟
            if i < len(test_prompts):
                logger.info("等待5秒后发送下一个请求...")
                time.sleep(5)
        
        logger.info("\\n=== 测试完成 ===")
        
    except Exception as e:
        logger.error(f"测试失败: {e}", exc_info=True)

if __name__ == "__main__":
    test_rate_limit()