#!/usr/bin/env python3
"""
测试包含换行符和空白行的JSON解析
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.utils.json_utils import safe_extract_json_with_fallback, clean_json_string, extract_json_from_string, fix_json_with_newlines

def test_json_with_newlines():
    """测试包含换行符的JSON解析"""
    
    # 测试用例1: 包含多个换行符的内容
    print("=== 测试用例1: 包含多个换行符的内容 ===")
    json_with_newlines = '''
    {
        "title": "第1章：迷雾中的灯塔",
        "summary": "艾丽森在神秘岛屿的探险中找到了一幅可能揭示弟弟失踪线索的古地图。",
        "content": "夜幕降临，岛屿的轮廓在月光下若隐若现，海浪拍打着岩石，发出沉闷的声响。

        艾丽森小心翼翼地沿着海岸线前进，她的脚步声被海浪声掩盖。突然，她发现了一个古老的灯塔，塔顶的灯光在黑暗中闪烁。

        她走近灯塔，发现门是开着的。里面传来微弱的声音，像是有人在说话。她犹豫了一下，还是决定进去看看。

        灯塔内部比她想象的要大得多，墙上挂满了古老的地图和航海图。在角落里，她发现了一个隐藏的抽屉，里面有一张泛黄的羊皮纸。

        当她展开羊皮纸时，她的心跳加速了。这是一张详细的地图，上面标注着她从未见过的地点和符号。更重要的是，地图的角落有一个她熟悉的标记——这是她弟弟失踪前一直在研究的符号。"
    }
    '''
    
    fallback_data = {
        "title": "生成失败",
        "summary": "内容生成失败",
        "content": "章节内容生成失败，请重试。"
    }
    
    result = safe_extract_json_with_fallback(json_with_newlines, fallback_data)
    print(f"解析结果: {result}")
    
    # 测试用例2: 包含空白行的内容
    print("\n=== 测试用例2: 包含空白行的内容 ===")
    json_with_blank_lines = '''
    {
        "title": "第2章：隐藏的真相",
        "summary": "主角发现了重要的线索。",
        "content": "这是一个重要的发现。

        主角感到非常兴奋。

        但是她也感到害怕。

        真相就在眼前。"
    }
    '''
    
    result2 = safe_extract_json_with_fallback(json_with_blank_lines, fallback_data)
    print(f"解析结果: {result2}")
    
    # 测试用例3: 包含制表符和多余空格的内容
    print("\n=== 测试用例3: 包含制表符和多余空格的内容 ===")
    json_with_tabs = '''
    {
        "title": "第3章：最后的决战",
        "summary": "最终决战即将开始。",
        "content": "主角深吸一口气，    准备迎接挑战。

        她的手中紧握着武器，    心中充满了决心。

        敌人就在前方，    战斗即将开始。"
    }
    '''
    
    result3 = safe_extract_json_with_fallback(json_with_tabs, fallback_data)
    print(f"解析结果: {result3}")
    
    # 测试用例4: 测试fix_json_with_newlines函数
    print("\n=== 测试用例4: 测试fix_json_with_newlines函数 ===")
    json_with_newlines = '''
    {
        "title": "测试标题",
        "content": "这是第一行。

        这是第二行。

        这是第三行。"
    }
    '''
    
    fixed = fix_json_with_newlines(json_with_newlines)
    print(f"修复前: {json_with_newlines}")
    print(f"修复后: {fixed}")
    
    # 测试用例5: 测试clean_json_string函数
    print("\n=== 测试用例5: 测试clean_json_string函数 ===")
    dirty_json = '''
    ```json
    {
        "title": "测试标题",
        "content": "这是第一行。

        这是第二行。

        这是第三行。"
    }
    ```
    '''
    
    cleaned = clean_json_string(dirty_json)
    print(f"清理前: {dirty_json}")
    print(f"清理后: {cleaned}")
    
    # 测试用例6: 测试extract_json_from_string函数
    print("\n=== 测试用例6: 测试extract_json_from_string函数 ===")
    json_in_text = '''
    这是前面的文本。
    
    {
        "title": "提取的标题",
        "content": "这是要提取的内容。

        包含换行符的内容。"
    }
    
    这是后面的文本。
    '''
    
    extracted = extract_json_from_string(json_in_text)
    print(f"提取的JSON: {extracted}")

if __name__ == "__main__":
    test_json_with_newlines()
    print("\n✅ 所有测试完成！") 