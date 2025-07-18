#!/usr/bin/env python3
"""
最终系统集成测试
验证所有组件是否正常工作
"""
import sys
import os
import json
import logging
import time

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.llm_service import LLMService
from app.db.session import SessionLocal
from app.services.task_manager import task_manager, TaskStatus
from app.db.models.task import TaskType

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_all_components():
    """测试所有核心组件"""
    results = {}
    
    # 测试1: LLM服务和JSON模式
    logger.info("=== 测试1: LLM服务和JSON模式 ===")
    try:
        llm_service = LLMService()
        
        response = llm_service.generate_text(
            prompt="""请生成一个简单的JSON配置：
            {
              "title": "测试小说",
              "status": "success"
            }""",
            response_format={"type": "json_object"},
            max_tokens=100
        )
        
        parsed = json.loads(response)
        if parsed.get('title') and parsed.get('status'):
            logger.info("✅ LLM服务和JSON模式正常")
            results['llm_json'] = True
        else:
            logger.error("❌ JSON响应格式不正确")
            results['llm_json'] = False
            
    except Exception as e:
        logger.error(f"❌ LLM服务测试失败: {e}")
        results['llm_json'] = False
    
    # 等待避免速率限制
    time.sleep(5)
    
    # 测试2: 数据库和任务系统
    logger.info("=== 测试2: 数据库和任务系统 ===")
    try:
        db = SessionLocal()
        task_manager.initialize(llm_service)
        
        # 创建测试任务
        task = task_manager.create_task(
            db=db,
            task_type=TaskType.AUTO_NOVEL,
            title="集成测试任务",
            description="测试数据库和任务系统",
            parameters={"test": True}
        )
        
        # 验证任务创建
        retrieved_task = task_manager.get_task(db, task.task_id)
        if retrieved_task and retrieved_task.title == "集成测试任务":
            logger.info("✅ 数据库和任务系统正常")
            results['database_tasks'] = True
        else:
            logger.error("❌ 任务创建或检索失败")
            results['database_tasks'] = False
            
        db.close()
        
    except Exception as e:
        logger.error(f"❌ 数据库和任务系统测试失败: {e}")
        results['database_tasks'] = False
    
    # 测试3: 配置生成
    logger.info("=== 测试3: 配置生成 ===")
    try:
        from app.services.auto_novel_service import AutoNovelGenerationService
        
        auto_novel_service = AutoNovelGenerationService(llm_service)
        
        # 使用简单的同步测试
        import asyncio
        
        async def test_config():
            return await auto_novel_service._generate_novel_config("测试想法")
        
        # 创建新的事件循环来避免冲突
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            config = loop.run_until_complete(test_config())
            
            if config and config.get('novel_config', {}).get('basic_settings', {}).get('title'):
                logger.info("✅ 配置生成正常")
                results['config_generation'] = True
            else:
                logger.error("❌ 配置生成失败")
                results['config_generation'] = False
        finally:
            loop.close()
            
    except Exception as e:
        logger.error(f"❌ 配置生成测试失败: {e}")
        results['config_generation'] = False
    
    return results

def test_api_endpoints():
    """测试API端点（如果服务器运行）"""
    logger.info("=== 测试4: API端点 ===")
    try:
        import requests
        
        # 测试基础API
        response = requests.get("http://localhost:8000/docs", timeout=5)
        if response.status_code == 200:
            logger.info("✅ 后端服务运行正常")
            return True
        else:
            logger.warning("⚠️ 后端服务可能未运行")
            return False
            
    except Exception as e:
        logger.warning(f"⚠️ API测试跳过（服务器可能未运行）: {e}")
        return False

def main():
    """主测试函数"""
    logger.info("开始最终系统集成测试...")
    logger.info("=" * 50)
    
    # 核心组件测试
    component_results = test_all_components()
    
    # API端点测试
    api_result = test_api_endpoints()
    
    # 结果总结
    logger.info("=" * 50)
    logger.info("=== 最终测试结果总结 ===")
    
    all_passed = True
    
    for test_name, result in component_results.items():
        status = "✅ 通过" if result else "❌ 失败"
        test_display = {
            'llm_json': 'LLM服务和JSON模式',
            'database_tasks': '数据库和任务系统',
            'config_generation': '配置生成'
        }.get(test_name, test_name)
        
        logger.info(f"{test_display}: {status}")
        if not result:
            all_passed = False
    
    api_status = "✅ 通过" if api_result else "⚠️ 跳过"
    logger.info(f"API端点测试: {api_status}")
    
    logger.info("=" * 50)
    
    if all_passed:
        print("\n🎉 所有核心组件测试通过！")
        print("✅ LLM连接正常")
        print("✅ JSON模式工作")
        print("✅ 数据库连接正常")
        print("✅ 任务系统工作")
        print("✅ 配置生成正常")
        print("\n🚀 '一键写小说'功能完全准备就绪！")
        
        if api_result:
            print("✅ 后端API服务正常运行")
        else:
            print("ℹ️ 提示：启动后端服务以测试完整功能")
            
        return True
    else:
        print("\n❌ 部分核心组件测试失败")
        print("请检查失败的组件并修复问题")
        return False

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