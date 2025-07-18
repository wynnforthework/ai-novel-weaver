#!/usr/bin/env python3
"""
测试LLM服务连接
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.llm_service import LLMService, TaskType
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_llm_connection():
    """测试LLM服务连接"""
    try:
        logger.info("初始化LLM服务...")
        llm_service = LLMService()
        
        logger.info("测试简单的文本生成...")
        prompt = "请用一句话描述春天的美景。"
        
        result = llm_service.generate_text(
            prompt=prompt,
            task_type=TaskType.CREATIVE_WRITING,
            max_tokens=100,
            temperature=0.7
        )
        
        if result and not result.startswith("Error:"):
            logger.info(f"✅ LLM连接测试成功!")
            logger.info(f"生成结果: {result}")
            return True
        else:
            logger.error(f"❌ LLM连接测试失败: {result}")
            return False
            
    except Exception as e:
        logger.error(f"❌ LLM服务初始化失败: {e}")
        return False

def test_moonshot_api():
    """直接测试Moonshot API连接"""
    import openai
    from dotenv import load_dotenv
    
    try:
        # 加载环境变量
        dotenv_path = os.path.join(os.path.dirname(__file__), '.env')
        load_dotenv(dotenv_path=dotenv_path)
        
        api_key = os.getenv("MOONSHOT_API_KEY")
        if not api_key:
            logger.error("❌ MOONSHOT_API_KEY 未找到")
            return False
        
        logger.info("直接测试Moonshot API连接...")
        
        client = openai.OpenAI(
            base_url="https://api.moonshot.cn/v1",
            api_key=api_key,
        )
        
        response = client.chat.completions.create(
            model="moonshot-v1-8k",
            messages=[
                {"role": "system", "content": "你是一个有用的助手。"},
                {"role": "user", "content": "请说一句话测试连接。"}
            ],
            max_tokens=50,
            temperature=0.7
        )
        
        content = response.choices[0].message.content
        if content:
            logger.info(f"✅ Moonshot API连接测试成功!")
            logger.info(f"响应内容: {content}")
            return True
        else:
            logger.error("❌ Moonshot API返回空内容")
            return False
            
    except Exception as e:
        logger.error(f"❌ Moonshot API连接测试失败: {e}")
        return False

def main():
    """主测试函数"""
    logger.info("开始测试LLM连接...")
    
    # 测试1: 直接API连接
    logger.info("\n" + "="*50)
    logger.info("测试1: 直接Moonshot API连接")
    logger.info("="*50)
    api_test = test_moonshot_api()
    
    # 测试2: LLM服务连接
    logger.info("\n" + "="*50)
    logger.info("测试2: LLM服务连接")
    logger.info("="*50)
    service_test = test_llm_connection()
    
    # 总结
    logger.info("\n" + "="*50)
    logger.info("测试总结")
    logger.info("="*50)
    logger.info(f"直接API连接: {'✅ 通过' if api_test else '❌ 失败'}")
    logger.info(f"LLM服务连接: {'✅ 通过' if service_test else '❌ 失败'}")
    
    if api_test and service_test:
        logger.info("🎉 所有连接测试都通过了！")
        return True
    else:
        logger.warning("⚠️ 部分连接测试失败，请检查配置。")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)