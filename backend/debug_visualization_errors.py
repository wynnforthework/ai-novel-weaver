#!/usr/bin/env python3
"""
调试其他可视化类型的错误
"""
import os
import sys
import requests
import json

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def debug_visualization_errors():
    """调试其他可视化类型的错误"""
    base_url = "http://localhost:8000/api/v1"
    novel_id = 9
    
    payload = {
        "options": {
            "output_format": "png",
            "width": 800,
            "height": 600
        }
    }
    
    viz_types = [
        "timeline",
        "world_map", 
        "character_arcs",
        "theme_analysis"
    ]
    
    print("=== 调试可视化错误 ===\n")
    
    for viz_type in viz_types:
        print(f"测试 {viz_type}...")
        
        try:
            url = f"{base_url}/visualizations/{novel_id}/{viz_type}"
            response = requests.post(url, json=payload)
            
            print(f"状态码: {response.status_code}")
            print(f"响应: {response.text}")
            
            if response.status_code != 200:
                # 尝试解析错误信息
                try:
                    error_data = response.json()
                    print(f"错误详情: {error_data.get('detail', 'Unknown error')}")
                except:
                    print(f"无法解析错误响应")
            
            print("-" * 50)
            
        except Exception as e:
            print(f"请求异常: {e}")
            print("-" * 50)

if __name__ == "__main__":
    debug_visualization_errors()