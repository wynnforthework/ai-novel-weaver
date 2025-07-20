#!/usr/bin/env python3
"""
测试拆书功能的脚本
"""

import requests
import time
import json

# API基础URL
BASE_URL = "http://localhost:8000/api/v1/book-analysis"

def test_upload_and_analyze():
    """测试文件上传和分析功能"""
    print("=== 测试拆书功能 ===")
    
    # 1. 上传文件
    print("\n1. 上传测试文件...")
    with open("test_novel.txt", "rb") as f:
        files = {"file": ("test_novel.txt", f, "text/plain")}
        response = requests.post(f"{BASE_URL}/upload", files=files)
    
    if response.status_code != 200:
        print(f"上传失败: {response.status_code}")
        return
    
    upload_data = response.json()
    analysis_id = upload_data["analysis_id"]
    print(f"上传成功，分析ID: {analysis_id}")
    
    # 2. 开始分析
    print("\n2. 开始分析...")
    analyze_data = {
        "analysis_id": analysis_id,
        "analysis_type": "full"
    }
    response = requests.post(f"{BASE_URL}/analyze", json=analyze_data)
    
    if response.status_code != 200:
        print(f"开始分析失败: {response.status_code}")
        return
    
    print("分析已开始，等待完成...")
    
    # 3. 轮询分析状态
    print("\n3. 检查分析状态...")
    max_attempts = 30  # 最多等待30次
    for i in range(max_attempts):
        response = requests.get(f"{BASE_URL}/status/{analysis_id}")
        if response.status_code == 200:
            status_data = response.json()
            status = status_data["status"]
            print(f"状态: {status}")
            
            if status == "completed":
                print("分析完成！")
                break
            elif status == "failed":
                print("分析失败！")
                return
        else:
            print(f"检查状态失败: {response.status_code}")
            return
        
        time.sleep(2)  # 等待2秒
    else:
        print("分析超时！")
        return
    
    # 4. 获取分析结果
    print("\n4. 获取分析结果...")
    response = requests.get(f"{BASE_URL}/result/{analysis_id}")
    
    if response.status_code != 200:
        print(f"获取结果失败: {response.status_code}")
        return
    
    result = response.json()
    
    # 5. 显示结果摘要
    print("\n=== 分析结果摘要 ===")
    print(f"小说标题: {result['novel_title']}")
    print(f"情节片段数量: {len(result['plot_segments'])}")
    print(f"角色数量: {len(result['characters'])}")
    print(f"世界元素数量: {len(result['world_elements'])}")
    print(f"大纲数量: {len(result['outlines'])}")
    
    # 显示情节片段
    print("\n=== 情节片段 ===")
    for i, segment in enumerate(result['plot_segments'], 1):
        print(f"{i}. {segment['title']}")
        print(f"   内容: {segment['content']}")
        print(f"   标签: {', '.join(segment['tags'])}")
        print(f"   位置: {segment['position']}")
        print()
    
    # 显示角色信息
    print("=== 角色信息 ===")
    for i, character in enumerate(result['characters'], 1):
        print(f"{i}. {character['name']} ({character['role']})")
        print(f"   描述: {character['description']}")
        print(f"   性格: {', '.join(character['personality'])}")
        print(f"   能力: {', '.join(character['abilities'])}")
        print()
    
    # 显示世界元素
    print("=== 世界元素 ===")
    for i, element in enumerate(result['world_elements'], 1):
        print(f"{i}. {element['name']} ({element['type']})")
        print(f"   描述: {element['description']}")
        print(f"   重要性: {element['importance']}")
        print()
    
    # 显示大纲
    print("=== 小说大纲 ===")
    for i, outline in enumerate(result['outlines'], 1):
        print(f"{i}. {outline['title']} ({outline['type']})")
        print(f"   内容: {outline['content']}")
        print()
    
    print("=== 测试完成 ===")

def test_list_analyses():
    """测试获取分析列表"""
    print("\n=== 测试分析列表 ===")
    
    response = requests.get(f"{BASE_URL}/list")
    
    if response.status_code != 200:
        print(f"获取列表失败: {response.status_code}")
        return
    
    analyses = response.json()
    print(f"找到 {len(analyses)} 个分析记录:")
    
    for i, analysis in enumerate(analyses, 1):
        print(f"{i}. {analysis['title']}")
        print(f"   状态: {analysis['status']}")
        print(f"   创建时间: {analysis['created_at']}")
        print(f"   情节: {analysis['plot_count']}, 角色: {analysis['character_count']}, 世界元素: {analysis['world_element_count']}")
        print()

if __name__ == "__main__":
    try:
        # 测试上传和分析
        test_upload_and_analyze()
        
        # 测试分析列表
        test_list_analyses()
        
    except requests.exceptions.ConnectionError:
        print("错误: 无法连接到服务器，请确保后端服务器正在运行")
    except FileNotFoundError:
        print("错误: 找不到测试文件 test_novel.txt")
    except Exception as e:
        print(f"错误: {e}") 