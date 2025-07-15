#!/usr/bin/env python3
"""
简单的字数控制测试
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def count_chinese_words(text: str) -> int:
    """简单的中文字数统计"""
    if not text:
        return 0
    # 移除空格、换行符等
    cleaned_text = text.replace(' ', '').replace('\n', '').replace('\r', '').replace('\t', '')
    return len(cleaned_text)

def test_word_count_function():
    """测试字数统计函数"""
    test_cases = [
        ("你好世界", 4),
        ("这是一个测试文本，包含中文字符。", 13),
        ("Hello 世界", 3),  # 只统计中文字符
        ("", 0),
        ("  \n\t  ", 0),
        ("第一章：神秘的开始\n\n在一个阳光明媚的早晨，主角踏上了冒险的旅程。", 24)
    ]
    
    print("=== 测试字数统计函数 ===")
    for text, expected in test_cases:
        actual = count_chinese_words(text)
        status = "✅" if actual == expected else "❌"
        print(f"{status} '{text[:20]}...' -> 预期: {expected}, 实际: {actual}")

def simulate_content_generation():
    """模拟内容生成的字数控制"""
    print("\n=== 模拟内容生成字数控制 ===")
    
    # 模拟生成的内容
    mock_contents = [
        "这是一个很短的内容。",  # 8字
        "这是一个中等长度的内容，包含了更多的描述和细节，让读者能够更好地理解故事的发展。",  # 32字
        "这是一个很长的内容，包含了大量的描述、对话和情节发展。故事从一个平凡的早晨开始，主角醒来后发现自己身处一个完全陌生的世界。这个世界充满了神秘的力量和危险的生物。主角必须学会适应这个新环境，同时寻找回到原来世界的方法。在这个过程中，他遇到了各种各样的人物，有善良的朋友，也有邪恶的敌人。每一次冒险都让他变得更加强大，也让他更加了解这个世界的真相。"  # 141字
    ]
    
    target_ranges = [
        (20, 30),  # 第一个内容太短
        (20, 40),  # 第二个内容符合
        (100, 150)  # 第三个内容符合
    ]
    
    for i, (content, (min_words, max_words)) in enumerate(zip(mock_contents, target_ranges)):
        word_count = count_chinese_words(content)
        is_valid = min_words <= word_count <= max_words
        
        print(f"\n内容 {i+1}:")
        print(f"  字数: {word_count}")
        print(f"  目标范围: {min_words}-{max_words}")
        print(f"  是否符合: {'✅ 是' if is_valid else '❌ 否'}")
        print(f"  内容预览: {content[:30]}...")
        
        if not is_valid:
            if word_count < min_words:
                print(f"  建议: 需要增加 {min_words - word_count} 字")
            else:
                print(f"  建议: 需要减少 {word_count - max_words} 字")

if __name__ == "__main__":
    test_word_count_function()
    simulate_content_generation()
    
    print("\n=== 总结 ===")
    print("字数控制的关键点：")
    print("1. 准确的字数统计（中文字符数）")
    print("2. 明确的字数要求提示")
    print("3. 生成后的字数验证")
    print("4. 不符合要求时的重试机制")
    print("5. 根据字数差异调整后续提示") 