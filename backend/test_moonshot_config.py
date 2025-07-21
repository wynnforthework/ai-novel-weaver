#!/usr/bin/env python3
"""
测试Moonshot配置
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_moonshot_config():
    """测试Moonshot配置"""
    print("=== 测试Moonshot配置 ===")
    
    # 1. 模拟moonshot设置
    print("\n1. 模拟Moonshot设置:")
    moonshot_settings_dict = {
        'mode': 'auto',
        'taskSpecific': False,
        'defaultModel': 'gpt-4',
        'defaultUrl': 'https://api.openai.com/v1',
        'selectedProvider': 'moonshot',  # 选择moonshot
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
                'apiKey': ''  # 将从环境变量获取
            }
        },
        'customProviders': []
    }
    
    print(f"  选中提供商: {moonshot_settings_dict['selectedProvider']}")
    print(f"  Moonshot配置: {moonshot_settings_dict['providers']['moonshot']}")
    
    # 2. 测试LLMSettings
    print("\n2. 测试LLMSettings:")
    from app.services.llm_service import LLMSettings
    moonshot_settings = LLMSettings(moonshot_settings_dict)
    print(f"  模式: {moonshot_settings.mode}")
    print(f"  选中提供商: {moonshot_settings.selected_provider}")
    print(f"  Moonshot配置: {moonshot_settings.providers.get('moonshot', 'NOT_FOUND')}")
    
    # 3. 测试LLMService配置获取
    print("\n3. 测试LLMService配置获取:")
    from app.services.llm_service import LLMService
    llm_service = LLMService(moonshot_settings)
    api_key, base_url, current_model = llm_service._get_current_provider_config()
    print(f"  API密钥: {'***' if api_key else '(空)'}")
    print(f"  基础URL: {base_url}")
    print(f"  当前模型: {current_model}")
    print(f"  LLM服务base_url: {llm_service.base_url}")
    print(f"  LLM服务current_model: {llm_service.current_model}")
    
    # 4. 检查环境变量
    print("\n4. 检查环境变量:")
    moonshot_key = os.getenv('MOONSHOT_API_KEY')
    print(f"  MOONSHOT_API_KEY: {'***' if moonshot_key else '(未设置)'}")
    
    if moonshot_key:
        print(f"  ✅ 找到MOONSHOT_API_KEY环境变量")
        if 'moonshot' in base_url:
            print(f"  ✅ 正确使用Moonshot配置")
        else:
            print(f"  ❌ 配置错误，应该使用Moonshot")
    else:
        print(f"  ⚠️ 未找到MOONSHOT_API_KEY环境变量")
    
    print("\n=== 测试完成 ===")
    print("建议:")
    print("1. 在前端设置页面选择'Moonshot AI'提供商")
    print("2. 或者确保MOONSHOT_API_KEY环境变量已设置")

if __name__ == "__main__":
    test_moonshot_config()
