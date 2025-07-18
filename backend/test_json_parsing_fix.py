#!/usr/bin/env python3
"""
测试JSON解析修复
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.utils.json_utils import safe_extract_json_with_fallback

def test_json_parsing():
    """测试JSON解析功能"""
    
    # 测试用例1: 正常的JSON
    print("=== 测试用例1: 正常JSON ===")
    normal_json = '''
    {
        "title": "第1章：迷雾中的灯塔",
        "summary": "艾丽森在神秘岛屿的探险中找到了一幅可能揭示弟弟失踪线索的古地图。",
        "content": "夜幕降临，岛屿的轮廓在月光下若隐若现，海浪拍打着岩石，发出沉闷的声响。"
    }
    '''
    
    fallback_data = {
        "title": "默认标题",
        "summary": "默认摘要",
        "content": "默认内容"
    }
    
    result = safe_extract_json_with_fallback(normal_json, fallback_data)
    print(f"解析结果: {result}")
    print(f"标题: {result.get('title')}")
    print(f"摘要: {result.get('summary')}")
    print(f"内容: {result.get('content')}")
    print()
    
    # 测试用例2: 截断的JSON
    print("=== 测试用例2: 截断的JSON ===")
    truncated_json = '''
    {
        "title": "第1章：迷雾中的灯塔",
        "summary": "艾丽森在神秘岛屿的探险中找到了一幅可能揭示弟弟失踪线索的古地图。",
        "content": "夜幕降临，岛屿的轮廓在月光下若隐若现，海浪拍打着岩石，发出沉闷的声响。然后一起走向灯塔的深处，准备揭开这个岛屿最深的秘密。"
    '''
    
    result = safe_extract_json_with_fallback(truncated_json, fallback_data)
    print(f"解析结果: {result}")
    print(f"标题: {result.get('title')}")
    print(f"摘要: {result.get('summary')}")
    print(f"内容: {result.get('content')}")
    print()
    
    # 测试用例3: 包含前缀的JSON
    print("=== 测试用例3: 包含前缀的JSON ===")
    prefixed_json = '''
    Here is the JSON object with the generated chapter content:
    {
        "title": "第1章：迷雾中的灯塔",
        "summary": "艾丽森在神秘岛屿的探险中找到了一幅可能揭示弟弟失踪线索的古地图。",
        "content": "夜幕降临，岛屿的轮廓在月光下若隐若现，海浪拍打着岩石，发出沉闷的声响。"
    }
    '''
    
    result = safe_extract_json_with_fallback(prefixed_json, fallback_data)
    print(f"解析结果: {result}")
    print(f"标题: {result.get('title')}")
    print(f"摘要: {result.get('summary')}")
    print(f"内容: {result.get('content')}")
    print()
    
    # 测试用例4: 错误信息
    print("=== 测试用例4: 错误信息 ===")
    error_json = "Error: API rate limit exceeded. Please try again later."
    
    result = safe_extract_json_with_fallback(error_json, fallback_data)
    print(f"解析结果: {result}")
    print(f"标题: {result.get('title')}")
    print(f"摘要: {result.get('summary')}")
    print(f"内容: {result.get('content')}")
    print()
    
    # 测试用例5: 空内容
    print("=== 测试用例5: 空内容 ===")
    empty_json = ""
    
    result = safe_extract_json_with_fallback(empty_json, fallback_data)
    print(f"解析结果: {result}")
    print(f"标题: {result.get('title')}")
    print(f"摘要: {result.get('summary')}")
    print(f"内容: {result.get('content')}")
    print()

if __name__ == "__main__":
    test_json_parsing()
    print("所有测试完成！") 