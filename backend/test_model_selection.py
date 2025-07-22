#!/usr/bin/env python3
"""
测试模型选择逻辑
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_model_selection():
    """测试模型选择逻辑"""
    print("=== 测试模型选择逻辑 ===")
    
    # 1. 获取当前LLM服务
    print("\n1. 获取当前LLM服务:")
    try:
        from app.api.v1.auto_novel import get_llm_service
        llm_service = get_llm_service()
        
        print(f"  LLM服务模式: {llm_service.settings.mode}")
        print(f"  选中提供商: {llm_service.settings.selected_provider}")
        print(f"  默认模型: {llm_service.settings.default_model}")
        print(f"  当前模型: {llm_service.current_model}")
        print(f"  基础URL: {llm_service.base_url}")
        
    except Exception as e:
        print(f"  ❌ 获取LLM服务失败: {e}")
        return
    
    # 2. 测试_select_model_for_task方法
    print("\n2. 测试_select_model_for_task方法:")
    try:
        from app.core.model_selection.task_type import TaskType
        
        # 测试不同任务类型
        test_tasks = [
            TaskType.WORLD_BUILDING,
            TaskType.CREATIVE_WRITING,
            TaskType.PLOT_DEVELOPMENT,
            None  # 无任务类型
        ]
        
        for task_type in test_tasks:
            selected_model = llm_service._select_model_for_task(task_type)
            print(f"  任务类型 {task_type}: 选择模型 {selected_model}")
            
    except Exception as e:
        print(f"  ❌ 测试_select_model_for_task失败: {e}")
    
    # 3. 测试generate_text方法的模型选择
    print("\n3. 测试generate_text方法的模型选择:")
    try:
        # 模拟generate_text的模型选择逻辑
        test_prompt = "测试提示"
        
        # 不指定模型，让系统自动选择
        print(f"  测试提示: {test_prompt}")
        print(f"  手动模式下应该使用: {llm_service.settings.default_model}")
        
        # 检查_select_model_for_task的返回值
        selected_model = llm_service._select_model_for_task(TaskType.WORLD_BUILDING)
        print(f"  实际选择的模型: {selected_model}")
        
        if selected_model == llm_service.settings.default_model:
            print(f"  ✅ 模型选择正确")
        else:
            print(f"  ❌ 模型选择错误，期望: {llm_service.settings.default_model}, 实际: {selected_model}")
            
    except Exception as e:
        print(f"  ❌ 测试generate_text模型选择失败: {e}")
    
    # 4. 检查设置详情
    print("\n4. 检查设置详情:")
    try:
        settings = llm_service.settings
        print(f"  模式: {settings.mode}")
        print(f"  任务特定: {settings.task_specific}")
        print(f"  默认模型: {settings.default_model}")
        print(f"  默认URL: {settings.default_url}")
        print(f"  选中提供商: {settings.selected_provider}")
        print(f"  任务模型配置: {settings.task_models}")
        print(f"  提供商配置: {settings.providers}")
        
    except Exception as e:
        print(f"  ❌ 检查设置详情失败: {e}")
    
    # 5. 检查是否有其他地方覆盖了模型选择
    print("\n5. 检查模型选择器是否被调用:")
    try:
        # 检查是否有模型选择器在起作用
        from app.core.agents.config_architect import ConfigArchitectAgent
        from app.core.model_selection.model_selector import ModelSelector
        
        model_selector = ModelSelector(llm_service)
        agent = ConfigArchitectAgent(llm_service)
        
        print(f"  Agent LLM服务模式: {agent.llm_service.settings.mode}")
        print(f"  Agent LLM服务当前模型: {agent.llm_service.current_model}")
        
        # 检查手动模式是否生效
        if agent.llm_service.settings.mode == 'manual':
            print(f"  ✅ Agent处于手动模式，应该使用: {agent.llm_service.current_model}")
        else:
            print(f"  ❌ Agent不在手动模式，模式为: {agent.llm_service.settings.mode}")
            
    except Exception as e:
        print(f"  ❌ 检查模型选择器失败: {e}")
    
    print("\n=== 测试完成 ===")
    print("如果显示模型选择错误，说明需要进一步修复模型选择逻辑")

if __name__ == "__main__":
    test_model_selection()
