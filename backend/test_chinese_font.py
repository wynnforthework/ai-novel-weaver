#!/usr/bin/env python3
"""
测试中文字体显示
"""
import requests
import json

def test_chinese_font():
    """测试中文字体显示"""
    print("测试小说结构可视化的中文字体显示...")
    
    url = 'http://localhost:8000/api/v1/visualizations/9/novel_structure'
    payload = {
        'options': {
            'output_format': 'png',
            'width': 800,
            'height': 600,
            'show_word_count': True,
            'show_status': True,
            'expand_chapters': True
        }
    }
    
    try:
        response = requests.post(url, json=payload)
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"生成成功: {result.get('url')}")
            print(f"标题: {result.get('title')}")
            
            # 尝试访问生成的文件
            file_url = f"http://localhost:8000{result.get('url')}"
            print(f"文件URL: {file_url}")
            
            file_response = requests.get(file_url)
            if file_response.status_code == 200:
                print("✅ 文件访问成功，中文字体应该已经修复！")
                print("请在浏览器中访问上述URL查看可视化图像，确认中文显示正常。")
            else:
                print(f"❌ 文件访问失败: {file_response.status_code}")
        else:
            print(f"❌ 生成失败: {response.text}")
            
    except Exception as e:
        print(f"❌ 请求失败: {e}")

if __name__ == "__main__":
    test_chinese_font()