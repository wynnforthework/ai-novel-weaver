#!/usr/bin/env python3
"""
测试角色关系可视化
"""
import os
import sys
import requests
import json

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_character_relationships_visualization():
    """测试角色关系可视化"""
    base_url = "http://localhost:8000/api/v1"
    
    # 测试生成角色关系可视化
    url = f"{base_url}/visualizations/1/character_relationships"
    
    payload = {
        "options": {
            "output_format": "png",
            "width": 800,
            "height": 600,
            "show_labels": True,
            "layout_algorithm": "spring"
        }
    }
    
    try:
        print(f"正在调用: {url}")
        print(f"请求数据: {json.dumps(payload, indent=2)}")
        
        response = requests.post(url, json=payload)
        
        print(f"响应状态码: {response.status_code}")
        print(f"响应内容: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"生成成功！文件URL: {result.get('url')}")
            
            # 尝试访问生成的文件
            file_url = f"http://localhost:8000{result.get('url')}"
            print(f"尝试访问文件: {file_url}")
            
            file_response = requests.get(file_url)
            print(f"文件访问状态码: {file_response.status_code}")
            
            if file_response.status_code == 200:
                print("文件访问成功！")
            else:
                print(f"文件访问失败: {file_response.text}")
        else:
            print(f"生成失败: {response.text}")
            
    except Exception as e:
        print(f"请求失败: {e}")

if __name__ == "__main__":
    test_character_relationships_visualization()