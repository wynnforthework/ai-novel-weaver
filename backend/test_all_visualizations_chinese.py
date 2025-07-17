#!/usr/bin/env python3
"""
测试所有可视化类型的中文字体显示
"""
import requests
import json

def test_all_visualizations_chinese():
    """测试所有可视化类型的中文字体显示"""
    base_url = "http://localhost:8000/api/v1"
    novel_id = 9
    
    viz_types = [
        "novel_structure",
        "character_relationships", 
        "timeline",
        "world_map",
        "character_arcs",
        "theme_analysis"
    ]
    
    payload = {
        "options": {
            "output_format": "png",
            "width": 800,
            "height": 600,
            "show_labels": True
        }
    }
    
    print("=== 测试所有可视化类型的中文字体显示 ===\n")
    
    for viz_type in viz_types:
        print(f"测试 {viz_type}...")
        
        try:
            url = f"{base_url}/visualizations/{novel_id}/{viz_type}"
            response = requests.post(url, json=payload)
            
            if response.status_code == 200:
                result = response.json()
                file_url = f"http://localhost:8000{result.get('url')}"
                print(f"✅ {viz_type} 生成成功")
                print(f"   文件URL: {file_url}")
                print(f"   标题: {result.get('title')}")
            else:
                print(f"❌ {viz_type} 生成失败: {response.status_code}")
                
        except Exception as e:
            print(f"❌ {viz_type} 请求失败: {e}")
            
        print("-" * 50)
    
    print("\n🎉 测试完成！")
    print("请在浏览器中访问上述URL查看可视化图像，确认中文显示正常。")
    print("如果中文显示正常，说明字体修复成功！")

if __name__ == "__main__":
    test_all_visualizations_chinese()