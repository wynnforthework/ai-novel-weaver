#!/usr/bin/env python3
"""
测试Moonlight设置是否正确应用
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.llm_service import LLMSettings, LLMService
from app.api.v1.llm_settings import _current_llm_settings, get_current_llm_settings

def test_moonlight_settings():
    """测试Moonlight设置功能"""
    print("=== 测试Moonlight设置应用 ===")
    
    # 1. 模拟前端发送的Moonlight设置
    print("\n1. 模拟前端Moonlight设置:")
    moonlight_settings_dict = {
        'mode': 'auto',
        'taskSpecific': False,
        'defaultModel': 'gpt-4',
        'defaultUrl': 'https://api.openai.com/v1',
        'selectedProvider': 'moonlight',  # 选择moonlight
        'selectedCustomProviderId': None,
        'taskModels': {},
        'providers': {
            'openrouter': {
                'url': 'https://openrouter.ai/api/v1',
                'model': 'anthropic/claude-3-sonnet',
                'enabled': False  # 禁用openrouter
            },
            'moonlight': {
                'url': 'https://api.moonlight.ai/v1',
                'model': 'moonlight/creative-writer',
                'enabled': True  # 启用moonlight
            }
        },
        'customProviders': []
    }
    
    print(f"  设置内容: {moonlight_settings_dict}")
    
    # 2. 创建LLMSettings对象
    print("\n2. 创建LLMSettings对象:")
    moonlight_settings = LLMSettings(moonlight_settings_dict)
    print(f"  模式: {moonlight_settings.mode}")
    print(f"  选中提供商: {moonlight_settings.selected_provider}")
    print(f"  提供商配置: {moonlight_settings.providers}")
    
    # 3. 模拟设置保存（更新全局设置）
    print("\n3. 模拟设置保存:")
    global _current_llm_settings
    from app.api.v1 import llm_settings
    llm_settings._current_llm_settings = moonlight_settings
    print(f"  全局设置已更新")
    
    # 4. 测试设置获取
    print("\n4. 测试设置获取:")
    retrieved_settings = get_current_llm_settings()
    if retrieved_settings:
        print(f"  获取成功: mode={retrieved_settings.mode}, provider={retrieved_settings.selected_provider}")
        print(f"  Moonlight配置: {retrieved_settings.providers.get('moonlight', 'NOT_FOUND')}")
    else:
        print(f"  获取失败: 返回None")
    
    # 5. 测试LLMService配置获取
    print("\n5. 测试LLMService配置获取:")
    llm_service = LLMService(moonlight_settings)
    api_key, base_url, current_model = llm_service._get_current_provider_config()
    print(f"  API密钥: {'***' if api_key else '(空)'}")
    print(f"  基础URL: {base_url}")
    print(f"  当前模型: {current_model}")
    print(f"  LLM服务base_url: {llm_service.base_url}")
    print(f"  LLM服务current_model: {llm_service.current_model}")
    
    # 6. 测试auto_novel.py中的服务获取
    print("\n6. 测试auto_novel.py中的服务获取:")
    try:
        from app.api.v1.auto_novel import get_llm_service
        auto_llm_service = get_llm_service()
        print(f"  Auto novel LLM服务base_url: {auto_llm_service.base_url}")
        print(f"  Auto novel LLM服务current_model: {auto_llm_service.current_model}")
        
        # 检查是否使用了moonlight配置
        if 'moonlight' in auto_llm_service.base_url:
            print(f"  ✅ 成功使用Moonlight配置")
        elif 'openrouter' in auto_llm_service.base_url:
            print(f"  ❌ 仍在使用OpenRouter配置")
        else:
            print(f"  ⚠️ 使用其他配置: {auto_llm_service.base_url}")
            
    except Exception as e:
        print(f"  获取失败: {e}")
    
    print("\n=== 测试完成 ===")

if __name__ == "__main__":
    test_moonlight_settings()
