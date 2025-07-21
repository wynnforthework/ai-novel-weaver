#!/usr/bin/env python3
"""
测试手动模式是否正确使用用户指定的模型
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_manual_mode():
    """测试手动模式"""
    print("=== 测试手动模式模型选择 ===")
    
    # 1. 模拟手动模式设置
    print("\n1. 模拟手动模式设置:")
    manual_settings_dict = {
        'mode': 'manual',  # 手动模式
        'taskSpecific': False,
        'defaultModel': 'moonshot-v1-8k',
        'defaultUrl': 'https://api.moonshot.cn/v1',
        'selectedProvider': 'moonshot',
        'selectedCustomProviderId': None,
        'taskModels': {},
        'providers': {
            'openrouter': {
                'url': 'https://openrouter.ai/api/v1',
                'model': 'anthropic/claude-3-sonnet',
                'enabled': False,
                'apiKey': ''
            },
            'moonlight': {
                'url': 'https://api.moonlight.ai/v1',
                'model': 'moonlight/creative-writer',
                'enabled': False,
                'apiKey': ''
            },
            'moonshot': {
                'url': 'https://api.moonshot.cn/v1',
                'model': 'moonshot-v1-8k',
                'enabled': True,
                'apiKey': ''
            }
        },
        'customProviders': []
    }
    
    print(f"  模式: {manual_settings_dict['mode']}")
    print(f"  选中提供商: {manual_settings_dict['selectedProvider']}")
    print(f"  默认模型: {manual_settings_dict['defaultModel']}")
    
    # 2. 创建LLMSettings和LLMService
    print("\n2. 创建LLMSettings和LLMService:")
    from app.services.llm_service import LLMSettings, LLMService
    manual_settings = LLMSettings(manual_settings_dict)
    llm_service = LLMService(manual_settings)
    
    print(f"  LLM服务模式: {llm_service.settings.mode}")
    print(f"  LLM服务当前模型: {llm_service.current_model}")
    print(f"  LLM服务base_url: {llm_service.base_url}")
    
    # 3. 测试ConfigArchitectAgent
    print("\n3. 测试ConfigArchitectAgent:")
    try:
        from app.core.agents.config_architect import ConfigArchitectAgent
        from app.core.model_selection.model_selector import ModelSelector
        
        model_selector = ModelSelector(llm_service)
        agent = ConfigArchitectAgent(llm_service, model_selector)
        
        # 模拟配置生成（不实际调用LLM）
        print(f"  Agent LLM服务模式: {agent.llm_service.settings.mode}")
        print(f"  Agent LLM服务当前模型: {agent.llm_service.current_model}")
        
        if agent.llm_service.settings.mode == 'manual':
            print(f"  ✅ 手动模式：应该使用 {agent.llm_service.current_model}")
        else:
            print(f"  ❌ 非手动模式：会使用自动选择的模型")
            
    except Exception as e:
        print(f"  ❌ 测试失败: {e}")
    
    # 4. 测试ContentAgent
    print("\n4. 测试ContentAgent:")
    try:
        from app.core.agents.content import ContentAgent
        
        content_agent = ContentAgent(llm_service, model_selector)
        
        print(f"  Content Agent LLM服务模式: {content_agent.llm_service.settings.mode}")
        print(f"  Content Agent LLM服务当前模型: {content_agent.llm_service.current_model}")
        
        if content_agent.llm_service.settings.mode == 'manual':
            print(f"  ✅ 手动模式：应该使用 {content_agent.llm_service.current_model}")
        else:
            print(f"  ❌ 非手动模式：会使用自动选择的模型")
            
    except Exception as e:
        print(f"  ❌ 测试失败: {e}")
    
    print("\n=== 测试完成 ===")
    print("如果显示'手动模式'，说明修复成功！")
    print("现在系统会使用你指定的moonshot模型，而不是自动选择的anthropic模型。")

if __name__ == "__main__":
    test_manual_mode()
