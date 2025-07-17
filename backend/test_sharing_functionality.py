#!/usr/bin/env python3
"""
测试分享功能
"""
import os
import sys
import requests
import json

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_sharing_functionality():
    """测试分享功能"""
    base_url = "http://localhost:8000/api/v1"
    
    # 测试小说ID
    novel_id = 9
    
    # 1. 首先生成一个可视化
    print("1. 生成可视化...")
    
    generate_url = f"{base_url}/visualizations/{novel_id}/character_relationships"
    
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
        response = requests.post(generate_url, json=payload)
        
        if response.status_code != 200:
            print(f"生成可视化失败: {response.status_code} - {response.text}")
            return
        
        result = response.json()
        print(f"可视化生成成功: {result.get('url')}")
        
    except Exception as e:
        print(f"生成可视化时出错: {e}")
        return
    
    # 2. 测试分享功能
    print("\n2. 测试分享功能...")
    
    share_url = f"{base_url}/visualizations/{novel_id}/character_relationships/share"
    
    share_payload = {
        "options": {
            "output_format": "png",
            "width": 800,
            "height": 600,
            "show_labels": True,
            "layout_algorithm": "spring"
        }
    }
    
    try:
        print(f"调用分享API: {share_url}")
        print(f"请求数据: {json.dumps(share_payload, indent=2)}")
        
        response = requests.post(share_url, json=share_payload)
        
        print(f"响应状态码: {response.status_code}")
        print(f"响应内容: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"分享成功！分享链接: {result.get('shareUrl')}")
            
            # 尝试访问分享链接
            share_link = result.get('shareUrl')
            if share_link:
                print(f"尝试访问分享链接: {share_link}")
                
                share_response = requests.get(share_link)
                print(f"分享链接访问状态码: {share_response.status_code}")
                
                if share_response.status_code == 200:
                    print("分享链接访问成功！")
                else:
                    print(f"分享链接访问失败: {share_response.text}")
        else:
            print(f"分享失败: {response.text}")
            
    except Exception as e:
        print(f"分享请求失败: {e}")

if __name__ == "__main__":
    test_sharing_functionality()