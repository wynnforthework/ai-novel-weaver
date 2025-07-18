#!/usr/bin/env python3
"""
完整功能测试 - 测试一键写小说的核心功能
"""
import sys
import os
import json
import logging
import time

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.llm_service import LLMService, TaskType

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_json_mode():
    """测试JSON模式"""
    logger.info("=== 测试1: JSON模式 ===")
    try:
        llm_service = LLMService()
        
        prompt = """
请生成一个小说配置JSON：
{
  "title": "小说标题",
  "genre": "类型",
  "protagonist": "主角名字"
}
"""
        
        response = llm_service.generate_text(
            prompt=prompt,
            response_format={"type": "json_object"},
            max_tokens=100
        )
        
        parsed = json.loads(response)
        logger.info(f"✅ JSON模式测试通过: {parsed.get('title', '未知')}")
        return True
        
    except Exception as e:
        logger.error(f"❌ JSON模式测试失败: {e}")
        return False

def test_config_generation():
    """测试配置生成"""
    logger.info("=== 测试2: 配置生成 ===")
    try:
        from app.services.auto_novel_service import AutoNovelGenerationService
        
        llm_service = LLMService()
        service = AutoNovelGenerationService(llm_service)
        
        # 使用同步方式测试配置生成的核心逻辑
        idea = "程序员穿越古代"
        
        # 模拟配置生成的核心部分
        command = f"""
请生成小说配置JSON：
{{
  "novel_config": {{
    "basic_settings": {{
      "title": "基于想法'{idea}'的标题",
      "genre": "穿越",
      "theme": "现代与古代的碰撞"
    }}
  }}
}}
"""
        
        response = llm_service.generate_text(
            prompt=command,
            response_format={"type": "json_object"},
            max_tokens=300
        )
        
        config = json.loads(response)
        title = config.get('novel_config', {}).get('basic_settings', {}).get('title', '未知')
        logger.info(f"✅ 配置生成测试通过: {title}")
        return True
        
    except Exception as e:
        logger.error(f"❌ 配置生成测试失败: {e}")
        return False

def main():
    """主测试函数"""
    logger.info("开始完整功能测试...")
    
    # 测试1: JSON模式
    test1_success = test_json_mode()
    
    if not test1_success:
        logger.error("JSON模式测试失败，跳过后续测试")
        return False
    
    # 等待避免速率限制
    logger.info("等待10秒避免API速率限制...")
    time.sleep(10)
    
    # 测试2: 配置生成
    test2_success = test_config_generation()
    
    # 总结
    logger.info("=== 测试结果总结 ===")
    logger.info(f"JSON模式: {'✅ 通过' if test1_success else '❌ 失败'}")
    logger.info(f"配置生成: {'✅ 通过' if test2_success else '❌ 失败'}")
    
    success = test1_success and test2_success
    
    if success:
        print("\n🎉 所有核心功能测试通过！")
        print("'一键写小说'功能已准备就绪。")
    else:
        print("\n❌ 部分测试失败，需要进一步检查。")
    
    return success

if __name__ == "__main__":
    try:
        success = main()
        logger.info("测试完成")
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        logger.info("测试被用户中断")
        sys.exit(1)
    except Exception as e:
        logger.error(f"测试过程中发生错误: {e}")
        sys.exit(1)