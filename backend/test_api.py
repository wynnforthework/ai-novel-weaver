#!/usr/bin/env python3
"""
测试API功能
"""
import requests
import json

def test_config_api():
    # 测试获取结构概览
    print("=== 测试获取结构概览 ===")
    try:
        response = requests.get('http://localhost:8000/api/v1/structure/novels/1/structure-overview')
        if response.status_code == 200:
            data = response.json()
            print(f"获取成功，当前配置: {data.get('config', {})}")
            current_chapters_per_arc = data.get('config', {}).get('chapters_per_arc', '未设置')
            print(f"当前chapters_per_arc: {current_chapters_per_arc}")
        else:
            print(f"获取失败: {response.status_code}, {response.text}")
    except Exception as e:
        print(f"请求失败: {e}")
    
    # 测试更新配置
    print("\n=== 测试更新配置 ===")
    config_data = {
        'target_word_count': 150000,
        'word_count_min': 800,
        'word_count_max': 1200,
        'language': 'Chinese',
        'chapters_per_arc': 7
    }
    
    try:
        response = requests.put('http://localhost:8000/api/v1/structure/novels/1/config', 
                               json=config_data,
                               headers={'Content-Type': 'application/json'})
        if response.status_code == 200:
            print("配置更新成功")
            print(f"响应: {response.json()}")
        else:
            print(f"配置更新失败: {response.status_code}, {response.text}")
    except Exception as e:
        print(f"请求失败: {e}")
    
    # 再次获取结构概览验证更新
    print("\n=== 验证更新结果 ===")
    try:
        response = requests.get('http://localhost:8000/api/v1/structure/novels/1/structure-overview')
        if response.status_code == 200:
            data = response.json()
            print(f"验证成功，更新后配置: {data.get('config', {})}")
            updated_chapters_per_arc = data.get('config', {}).get('chapters_per_arc', '未设置')
            print(f"更新后chapters_per_arc: {updated_chapters_per_arc}")
        else:
            print(f"验证失败: {response.status_code}, {response.text}")
    except Exception as e:
        print(f"请求失败: {e}")

if __name__ == "__main__":
    test_config_api() 