#!/usr/bin/env python3
"""
测试配置端点
"""
import requests
import json

def test_config_endpoint():
    base_url = "http://localhost:8000"
    
    # 测试获取小说列表
    print("=== 测试获取小说列表 ===")
    try:
        response = requests.get(f'{base_url}/api/v1/novels/debug/simple')
        if response.status_code == 200:
            novels = response.json()
            print(f"找到 {len(novels)} 个小说")
            for novel in novels:
                print(f"小说 ID: {novel['id']}, 标题: {novel['title']}")
        else:
            print(f"获取小说列表失败: {response.status_code}, {response.text}")
    except Exception as e:
        print(f"请求失败: {e}")
    
    # 测试获取小说配置
    print("\n=== 测试获取小说配置 ===")
    try:
        response = requests.get(f'{base_url}/api/v1/structure/novels/1/config')
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
        if response.status_code == 200:
            config = response.json()
            print(f"配置获取成功: {config}")
        else:
            print(f"配置获取失败: {response.status_code}, {response.text}")
    except Exception as e:
        print(f"请求失败: {e}")

if __name__ == "__main__":
    test_config_endpoint() 