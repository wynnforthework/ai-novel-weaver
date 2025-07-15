#!/usr/bin/env python3
"""
测试模型切换功能
"""
import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.llm_service import LLMService, TaskType

async def test_model_switching():
    """测试模型切换功能"""
    print("=== LLM模型切换功能测试 ===")
    
    try:
        # 初始化LLM服务
        llm_service = LLMService()
        
        # 1. 测试获取可用模型
        print("\n1. 获取可用模型:")
        available_models = llm_service.get_available_models()
        print(f"可用模型数量: {len(available_models)}")
        for model_id, config in list(available_models.items())[:3]:  # 显示前3个
            print(f"  - {config.name} ({config.provider.value}): {config.description}")
        
        # 2. 测试任务类型推荐
        print("\n2. 创意写作任务推荐模型:")
        recommended = llm_service.get_recommended_models_for_task(TaskType.CREATIVE_WRITING)
        for model in recommended[:3]:
            print(f"  - {model.name}: {', '.join(model.strengths)}")
        
        # 3. 测试模型切换
        print("\n3. 测试模型切换:")
        original_model = llm_service.get_current_model_for_task(TaskType.CREATIVE_WRITING)
        print(f"创意写作原始模型: {original_model}")
        
        # 切换到另一个模型
        new_model = "anthropic/claude-3-haiku-20240307"
        llm_service.set_model_for_task(TaskType.CREATIVE_WRITING, new_model)
        current_model = llm_service.get_current_model_for_task(TaskType.CREATIVE_WRITING)
        print(f"切换后模型: {current_model}")
        
        # 4. 测试不同模型的生成效果
        print("\n4. 测试不同模型生成效果:")
        test_prompt = "请写一个关于勇敢小猫的短故事开头。"
        
        # 使用当前模型
        print(f"\n使用 {current_model}:")
        result1 = llm_service.generate_text(
            test_prompt, 
            task_type=TaskType.CREATIVE_WRITING,
            max_tokens=150
        )
        print(f"生成结果: {result1[:100]}...")
        
        # 切换到另一个模型测试
        another_model = "openai/gpt-4o-mini"
        llm_service.set_model_for_task(TaskType.CREATIVE_WRITING, another_model)
        print(f"\n使用 {another_model}:")
        result2 = llm_service.generate_text(
            test_prompt, 
            task_type=TaskType.CREATIVE_WRITING,
            max_tokens=150
        )
        print(f"生成结果: {result2[:100]}...")
        
        # 5. 测试使用统计
        print("\n5. 模型使用统计:")
        stats = llm_service.get_model_usage_stats()
        print(f"当前配置: {stats['current_models']}")
        print(f"可用提供商: {stats['providers']}")
        
        print("\n=== 测试完成 ===")
        
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_model_switching()) 