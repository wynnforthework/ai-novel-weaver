#!/usr/bin/env python3
"""
测试JSON模式修复
"""
import sys
import os
import asyncio
import logging

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.llm_service import LLMService, TaskType

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_json_mode():
    """测试JSON模式功能"""
    try:
        logger.info("初始化LLM服务...")
        llm_service = LLMService()
        
        logger.info("测试JSON模式...")
        
        # 测试JSON模式的提示
        prompt = """
请生成一个小说配置的JSON，包含以下信息：
- 标题：一个关于程序员穿越的故事
- 主角：李明，一个资深程序员
- 背景：古代中国
- 主要冲突：用现代编程思维解决古代问题

请严格按照以下JSON格式返回：
{
  "novel_config": {
    "basic_settings": {
      "title": "标题",
      "genre": "类型",
      "theme": "主题"
    },
    "characters": {
      "protagonist": {
        "name": "主角姓名",
        "description": "主角描述"
      }
    },
    "world_building": {
      "setting": "背景设定",
      "time_period": "时代"
    }
  }
}
"""
        
        # 使用JSON模式
        response = llm_service.generate_text(
            prompt=prompt,
            task_type=TaskType.CREATIVE_WRITING,
            response_format={"type": "json_object"}
        )
        
        logger.info(f"LLM响应: {response[:200]}...")
        
        # 尝试解析JSON
        import json
        try:
            parsed_json = json.loads(response)
            logger.info("✅ JSON解析成功!")
            logger.info(f"生成的标题: {parsed_json.get('novel_config', {}).get('basic_settings', {}).get('title', '未找到')}")
            return True
        except json.JSONDecodeError as e:
            logger.error(f"❌ JSON解析失败: {e}")
            logger.error(f"原始响应: {response}")
            return False
            
    except Exception as e:
        logger.error(f"测试失败: {e}", exc_info=True)
        return False

async def test_config_generation():
    """测试配置生成"""
    try:
        logger.info("测试配置生成...")
        
        from app.services.auto_novel_service import AutoNovelGenerationService
        
        llm_service = LLMService()
        auto_novel_service = AutoNovelGenerationService(llm_service)
        
        # 测试配置生成
        config = await auto_novel_service._generate_novel_config(
            "一个程序员意外穿越到古代，用现代编程思维解决古代问题的故事"
        )
        
        if config and config.get('novel_config', {}).get('basic_settings', {}).get('title'):
            logger.info("✅ 配置生成测试成功!")
            logger.info(f"生成的标题: {config['novel_config']['basic_settings']['title']}")
            return True
        else:
            logger.error("❌ 配置生成测试失败!")
            logger.error(f"配置内容: {config}")
            return False
            
    except Exception as e:
        logger.error(f"配置生成测试失败: {e}")
        return False

if __name__ == "__main__":
    async def run_tests():
        logger.info("=== 开始JSON模式测试 ===")
        
        # 测试1: 基础JSON模式
        test1_success = await test_json_mode()
        
        # 等待一段时间避免速率限制
        logger.info("等待30秒避免API速率限制...")
        await asyncio.sleep(30)
        
        # 测试2: 配置生成
        test2_success = await test_config_generation()
        
        # 总结
        logger.info("=== 测试结果总结 ===")
        logger.info(f"基础JSON模式测试: {'✅ 通过' if test1_success else '❌ 失败'}")
        logger.info(f"配置生成测试: {'✅ 通过' if test2_success else '❌ 失败'}")
        
        if test1_success and test2_success:
            print("\n🎉 所有JSON模式测试通过！")
            return True
        else:
            print("\n❌ 部分测试失败，需要进一步调试。")
            return False
    
    success = asyncio.run(run_tests())
    sys.exit(0 if success else 1)