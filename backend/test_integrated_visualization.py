#!/usr/bin/env python3
"""
测试前后端集成的可视化功能
"""
import os
import sys
import requests
import json
import time
import webbrowser

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_integrated_visualization():
    """测试前后端集成的可视化功能"""
    # 后端API基础URL
    backend_url = "http://localhost:8000/api/v1"
    # 前端URL
    frontend_url = "http://localhost:3000"
    
    # 测试小说ID
    novel_id = 9  # 使用之前出错的小说ID
    
    # 1. 首先测试后端API是否正常工作
    print("1. 测试后端API...")
    
    # 测试生成角色关系可视化
    api_url = f"{backend_url}/visualizations/{novel_id}/character_relationships"
    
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
        print(f"调用后端API: {api_url}")
        response = requests.post(api_url, json=payload)
        
        print(f"响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"后端API测试成功！文件URL: {result.get('url')}")
            
            # 尝试访问生成的文件
            file_url = f"http://localhost:8000{result.get('url')}"
            print(f"尝试访问文件: {file_url}")
            
            file_response = requests.get(file_url)
            
            if file_response.status_code == 200:
                print("文件访问成功！")
            else:
                print(f"文件访问失败: {file_response.status_code}")
                return
        else:
            print(f"后端API测试失败: {response.text}")
            return
            
    except Exception as e:
        print(f"后端API请求失败: {e}")
        return
    
    # 2. 测试前端集成
    print("\n2. 测试前端集成...")
    
    # 构建前端可视化URL
    frontend_viz_url = f"{frontend_url}/?view=editor&novelId={novel_id}&visualization=character_relationships"
    
    print(f"前端可视化URL: {frontend_viz_url}")
    print("尝试在浏览器中打开此URL...")
    
    # 尝试在浏览器中打开URL
    try:
        webbrowser.open(frontend_viz_url)
        print("已在浏览器中打开可视化页面。请检查是否正常显示。")
    except Exception as e:
        print(f"无法自动打开浏览器: {e}")
        print(f"请手动访问: {frontend_viz_url}")
    
    print("\n测试完成！")
    print("如果前端页面正常显示角色关系可视化，则表示问题已修复。")
    print("如果仍然出现错误，请检查浏览器控制台和后端日志获取详细信息。")

if __name__ == "__main__":
    test_integrated_visualization()