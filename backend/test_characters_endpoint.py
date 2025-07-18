#!/usr/bin/env python3
"""
测试角色API端点
"""

import requests
import json

def test_characters_endpoint():
    """测试角色API端点"""
    base_url = "http://localhost:8000/api/v1"
    
    # 测试获取小说角色
    print("=== 测试获取小说角色 ===")
    try:
        response = requests.get(f"{base_url}/novels/18/characters")
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"响应数据: {json.dumps(data, indent=2, ensure_ascii=False)}")
        else:
            print(f"错误响应: {response.text}")
    except Exception as e:
        print(f"请求失败: {e}")
    
    print("\n=== 测试获取基本角色信息 ===")
    try:
        response = requests.get(f"{base_url}/novels/18/characters/basic")
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"响应数据: {json.dumps(data, indent=2, ensure_ascii=False)}")
        else:
            print(f"错误响应: {response.text}")
    except Exception as e:
        print(f"请求失败: {e}")
    
    print("\n=== 测试获取角色发展信息 ===")
    try:
        response = requests.get(f"{base_url}/novels/18/characters/development")
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"响应数据: {json.dumps(data, indent=2, ensure_ascii=False)}")
        else:
            print(f"错误响应: {response.text}")
    except Exception as e:
        print(f"请求失败: {e}")

if __name__ == "__main__":
    test_characters_endpoint() 