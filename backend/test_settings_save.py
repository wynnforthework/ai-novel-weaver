#!/usr/bin/env python3
"""
测试前端保存LLM设置功能
"""
import requests
import json

def test_settings_save():
    """测试设置保存功能"""
    print("=== 测试LLM设置保存功能 ===")
    
    # 模拟前端发送的设置数据
    test_settings = {
        "mode": "manual",
        "taskSpecific": False,
        "defaultModel": "moonshot-v1-auto",
        "defaultUrl": "https://api.moonshot.cn/v1",
        "selectedProvider": "moonshot",
        "selectedCustomProviderId": None,
        "taskModels": {
            "story_generation": {
                "model": "moonshot-v1-auto",
                "url": "https://api.moonshot.cn/v1"
            },
            "character_development": {
                "model": "moonshot-v1-auto",
                "url": "https://api.moonshot.cn/v1"
            },
            "world_building": {
                "model": "moonshot-v1-auto",
                "url": "https://api.moonshot.cn/v1"
            }
        },
        "providers": {
            "openrouter": {
                "url": "https://openrouter.ai/api/v1",
                "model": "anthropic/claude-3-sonnet",
                "enabled": False,
                "apiKey": ""
            },
            "moonlight": {
                "url": "https://api.moonlight.ai/v1",
                "model": "moonlight/creative-writer",
                "enabled": False,
                "apiKey": ""
            },
            "moonshot": {
                "url": "https://api.moonshot.cn/v1",
                "model": "moonshot-v1-auto",
                "enabled": True,
                "apiKey": "sk-RuR4M0wVnEBLtPUp8SeJwDNxSefY5xJnf67jukFKRDLLUmXe"
            }
        },
        "customProviders": []
    }
    
    # 1. 测试保存设置
    print("\n1. 测试保存设置到后端:")
    try:
        response = requests.post(
            'http://localhost:8000/api/v1/settings/llm-settings',
            headers={'Content-Type': 'application/json'},
            json=test_settings,
            timeout=10
        )
        
        print(f"  状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"  ✅ 保存成功: {result.get('message')}")
        else:
            print(f"  ❌ 保存失败: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("  ❌ 连接失败: 后端服务可能未启动")
        return
    except Exception as e:
        print(f"  ❌ 请求异常: {e}")
        return
    
    # 2. 测试获取设置
    print("\n2. 测试获取设置:")
    try:
        response = requests.get(
            'http://localhost:8000/api/v1/settings/llm-settings',
            timeout=10
        )
        
        print(f"  状态码: {response.status_code}")
        
        if response.status_code == 200:
            settings = response.json()
            print(f"  ✅ 获取成功")
            print(f"  模式: {settings.get('mode')}")
            print(f"  提供商: {settings.get('selectedProvider')}")
            print(f"  模型: {settings.get('defaultModel')}")
        else:
            print(f"  ❌ 获取失败: {response.text}")
            
    except Exception as e:
        print(f"  ❌ 请求异常: {e}")
    
    # 3. 检查文件是否保存
    print("\n3. 检查设置文件:")
    import os
    settings_file = "llm_settings.json"
    
    if os.path.exists(settings_file):
        print(f"  ✅ 设置文件存在: {settings_file}")
        try:
            with open(settings_file, 'r', encoding='utf-8') as f:
                saved_settings = json.load(f)
            
            print(f"  文件中的模式: {saved_settings.get('mode')}")
            print(f"  文件中的提供商: {saved_settings.get('selectedProvider')}")
            print(f"  文件中的模型: {saved_settings.get('defaultModel')}")
            
            # 检查moonshot配置
            moonshot_config = saved_settings.get('providers', {}).get('moonshot', {})
            if moonshot_config.get('apiKey'):
                print(f"  ✅ Moonshot API密钥已保存")
            else:
                print(f"  ❌ Moonshot API密钥未保存")
                
        except Exception as e:
            print(f"  ❌ 读取文件失败: {e}")
    else:
        print(f"  ❌ 设置文件不存在: {settings_file}")
    
    print("\n=== 测试完成 ===")

if __name__ == "__main__":
    test_settings_save()
