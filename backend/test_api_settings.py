#!/usr/bin/env python3
"""
测试API设置保存和获取
"""
import sys
import os
import requests
import json

def test_api_settings():
    """测试API设置功能"""
    print("=== 测试API设置保存和获取 ===")
    
    # 1. 模拟前端发送的Moonlight设置
    print("\n1. 准备Moonlight设置:")
    moonlight_settings = {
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
    
    print(f"  选中提供商: {moonlight_settings['selectedProvider']}")
    print(f"  Moonlight配置: {moonlight_settings['providers']['moonlight']}")
    
    # 2. 发送设置到后端API
    print("\n2. 发送设置到后端API:")
    try:
        response = requests.post(
            'http://localhost:8000/api/v1/settings/llm-settings',
            headers={'Content-Type': 'application/json'},
            json=moonlight_settings,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"  ✅ 设置保存成功: {result['message']}")
        else:
            print(f"  ❌ 设置保存失败: {response.status_code} - {response.text}")
            return
            
    except Exception as e:
        print(f"  ❌ 请求失败: {e}")
        return
    
    # 3. 获取设置验证
    print("\n3. 获取设置验证:")
    try:
        response = requests.get(
            'http://localhost:8000/api/v1/settings/llm-settings',
            timeout=10
        )
        
        if response.status_code == 200:
            settings = response.json()
            print(f"  获取成功:")
            print(f"    模式: {settings.get('mode')}")
            print(f"    选中提供商: {settings.get('selectedProvider')}")
            print(f"    Moonlight配置: {settings.get('providers', {}).get('moonlight', 'NOT_FOUND')}")
            
            if settings.get('selectedProvider') == 'moonlight':
                print(f"  ✅ 设置正确保存为moonlight")
            else:
                print(f"  ❌ 设置保存错误，当前为: {settings.get('selectedProvider')}")
        else:
            print(f"  ❌ 获取设置失败: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"  ❌ 请求失败: {e}")
    
    # 4. 测试一键写小说API（不实际执行，只检查LLM服务配置）
    print("\n4. 测试一键写小说API的LLM服务配置:")
    try:
        # 这里我们可以调用一个测试端点来检查LLM服务配置
        # 或者直接查看日志
        print("  请查看后端日志中的LLM服务配置信息")
        
    except Exception as e:
        print(f"  ❌ 测试失败: {e}")
    
    print("\n=== 测试完成 ===")
    print("请在前端设置页面将提供商改为moonlight，保存设置，然后运行此测试")

if __name__ == "__main__":
    test_api_settings()
