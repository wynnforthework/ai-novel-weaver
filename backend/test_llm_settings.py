#!/usr/bin/env python3
"""
测试LLM设置是否正确传递和应用
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.llm_service import LLMSettings, get_llm_service_with_settings
from app.api.v1.llm_settings import _current_llm_settings

def test_llm_settings():
    """测试LLM设置功能"""
    print("=== 测试LLM设置传递 ===")
    
    # 1. 测试默认设置
    print("\n1. 测试默认设置:")
    default_settings = LLMSettings()
    print(f"  默认模式: {default_settings.mode}")
    print(f"  默认提供商: {default_settings.selected_provider}")
    print(f"  默认模型: {default_settings.default_model}")
    print(f"  默认URL: {default_settings.default_url}")
    
    # 2. 测试自定义设置
    print("\n2. 测试自定义设置:")
    custom_settings_dict = {
        'mode': 'auto',
        'taskSpecific': False,
        'defaultModel': 'gpt-4',
        'defaultUrl': 'https://api.openai.com/v1',
        'selectedProvider': 'moonlight',
        'selectedCustomProviderId': None,
        'taskModels': {},
        'providers': {
            'openrouter': {
                'url': 'https://openrouter.ai/api/v1',
                'model': 'anthropic/claude-3-sonnet',
                'enabled': False
            },
            'moonlight': {
                'url': 'https://api.moonlight.ai/v1',
                'model': 'moonlight/creative-writer',
                'enabled': True
            }
        },
        'customProviders': []
    }
    
    custom_settings = LLMSettings(custom_settings_dict)
    print(f"  自定义模式: {custom_settings.mode}")
    print(f"  自定义提供商: {custom_settings.selected_provider}")
    print(f"  自定义模型: {custom_settings.default_model}")
    print(f"  自定义URL: {custom_settings.default_url}")
    
    # 3. 测试提供商配置获取
    print("\n3. 测试提供商配置获取:")
    from app.services.llm_service import LLMService
    
    llm_service = LLMService(custom_settings)
    api_key, base_url, current_model = llm_service._get_current_provider_config()
    print(f"  获取的API密钥: {'***' if api_key else '(空)'}")
    print(f"  获取的基础URL: {base_url}")
    print(f"  获取的当前模型: {current_model}")
    
    # 4. 测试全局服务获取
    print("\n4. 测试全局服务获取:")
    try:
        global_service = get_llm_service_with_settings()
        print(f"  全局服务创建成功")
        print(f"  全局服务基础URL: {global_service.base_url}")
        print(f"  全局服务当前模型: {global_service.current_model}")
    except Exception as e:
        print(f"  全局服务创建失败: {e}")
    
    print("\n=== 测试完成 ===")

if __name__ == "__main__":
    test_llm_settings()
