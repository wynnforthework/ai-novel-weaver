#!/usr/bin/env python3
"""
简单的JSON模式测试
"""
import sys
import os
import json
import logging

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.llm_service import LLMService, TaskType

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_json_mode():
    """测试JSON模式功能"""
    try:
        logger.info("初始化LLM服务...")
        llm_service = LLMService()
        
        logger.info("测试JSON模式...")
        
        # 简单的JSON测试提示
        prompt = """
请生成一个简单的JSON配置，包含小说的基本信息。

请严格按照以下JSON格式返回，不要包含任何其他文本：
{
  "title": "程序员穿越记",
  "genre": "穿越奇幻",
  "protagonist": "李明",
  "setting": "古代中国"
}
"""
        
        # 使用JSON模式
        response = llm_service.generate_text(
            prompt=prompt,
            task_type=TaskType.CREATIVE_WRITING,
            response_format={"type": "json_object"},
            max_tokens=200
        )
        
        logger.info(f"LLM响应: {response}")
        
        # 尝试解析JSON
        try:
            parsed_json = json.loads(response)
            logger.info("✅ JSON解析成功!")
            logger.info(f"生成的标题: {parsed_json.get('title', '未找到')}")
            logger.info(f"主角: {parsed_json.get('protagonist', '未找到')}")
            return True
        except json.JSONDecodeError as e:
            logger.error(f"❌ JSON解析失败: {e}")
            logger.error(f"原始响应: {response}")
            return False
            
    except Exception as e:
        logger.error(f"测试失败: {e}", exc_info=True)
        return False

if __name__ == "__main__":
    logger.info("=== 开始简单JSON模式测试 ===")
    
    success = test_json_mode()
    
    if success:
        print("\n🎉 JSON模式测试通过！")
        print("现在可以安全地使用'一键写小说'功能了。")
    else:
        print("\n❌ JSON模式测试失败。")
    
    logger.info("测试完成，正在退出...")
    sys.exit(0 if success else 1)