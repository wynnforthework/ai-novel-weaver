"""
字数统计工具
"""
import re
from typing import Dict, Any

def count_chinese_words(text: str) -> int:
    """
    统计中文字数
    对于中文文本，每个汉字算作一个词
    """
    if not text:
        return 0
    
    # 移除空格、换行符等
    cleaned_text = text.replace(' ', '').replace('\n', '').replace('\r', '').replace('\t', '')
    
    # 统计字符数（对于中文，字符数即为词数）
    return len(cleaned_text)

def analyze_word_count(text: str) -> Dict[str, Any]:
    """
    分析文本的字数统计
    """
    if not text:
        return {
            "total_chars": 0,
            "chinese_words": 0,
            "english_words": 0,
            "punctuation_count": 0,
            "line_count": 0,
            "paragraph_count": 0
        }
    
    # 基本统计
    total_chars = len(text)
    line_count = len(text.split('\n'))
    paragraph_count = len([p for p in text.split('\n\n') if p.strip()])
    
    # 中文字符统计
    chinese_pattern = re.compile(r'[\u4e00-\u9fff]')
    chinese_chars = chinese_pattern.findall(text)
    chinese_words = len(chinese_chars)
    
    # 英文单词统计
    english_pattern = re.compile(r'[a-zA-Z]+')
    english_words = len(english_pattern.findall(text))
    
    # 标点符号统计
    punctuation_pattern = re.compile(r'[^\w\s]')
    punctuation_count = len(punctuation_pattern.findall(text))
    
    return {
        "total_chars": total_chars,
        "chinese_words": chinese_words,
        "english_words": english_words,
        "punctuation_count": punctuation_count,
        "line_count": line_count,
        "paragraph_count": paragraph_count,
        "effective_word_count": chinese_words + english_words  # 有效词数
    }

def is_word_count_valid(text: str, min_words: int, max_words: int) -> Dict[str, Any]:
    """
    检查文本字数是否符合要求
    """
    word_count = count_chinese_words(text)
    analysis = analyze_word_count(text)
    
    is_valid = min_words <= word_count <= max_words
    
    return {
        "is_valid": is_valid,
        "word_count": word_count,
        "target_range": f"{min_words}-{max_words}",
        "analysis": analysis,
        "validation_message": get_validation_message(word_count, min_words, max_words)
    }

def get_validation_message(word_count: int, min_words: int, max_words: int) -> str:
    """
    获取字数验证消息
    """
    if word_count < min_words:
        diff = min_words - word_count
        return f"字数不足，需要增加 {diff} 字（当前 {word_count} 字，要求 {min_words}-{max_words} 字）"
    elif word_count > max_words:
        diff = word_count - max_words
        return f"字数超出，需要减少 {diff} 字（当前 {word_count} 字，要求 {min_words}-{max_words} 字）"
    else:
        return f"字数符合要求（{word_count} 字，要求 {min_words}-{max_words} 字）"

def format_word_count_feedback(word_count: int, min_words: int, max_words: int) -> str:
    """
    格式化字数反馈，用于LLM提示
    """
    if word_count < min_words:
        return f"内容太短，当前只有 {word_count} 字，需要至少 {min_words} 字。请增加更多的描述、对话和细节。"
    elif word_count > max_words:
        return f"内容太长，当前有 {word_count} 字，需要控制在 {max_words} 字以内。请精简内容，保持核心情节。"
    else:
        return f"字数符合要求（{word_count} 字）"

# Alias for backward compatibility
def count_words(text: str) -> int:
    """
    统计文本字数（兼容性函数）
    """
    return count_chinese_words(text) 