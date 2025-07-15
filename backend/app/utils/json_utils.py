"""
JSON工具函数
"""
import json
import re
from typing import Optional

def extract_json_from_string(text: str) -> Optional[str]:
    """
    从字符串中提取JSON对象
    
    Args:
        text: 包含JSON的字符串
        
    Returns:
        提取的JSON字符串，如果没有找到则返回None
    """
    if not text or not isinstance(text, str):
        return None
    
    # 检查是否是LLM错误信息
    if text.startswith("Error:"):
        return None
    
    # 尝试直接解析整个字符串
    try:
        json.loads(text.strip())
        return text.strip()
    except json.JSONDecodeError:
        pass
    
    # 查找被```json```包围的JSON
    json_pattern = r'```json\s*\n(.*?)\n```'
    match = re.search(json_pattern, text, re.DOTALL)
    if match:
        json_str = match.group(1).strip()
        try:
            json.loads(json_str)
            return json_str
        except json.JSONDecodeError:
            pass
    
    # 查找被```包围的JSON
    json_pattern = r'```\s*\n(.*?)\n```'
    match = re.search(json_pattern, text, re.DOTALL)
    if match:
        json_str = match.group(1).strip()
        try:
            json.loads(json_str)
            return json_str
        except json.JSONDecodeError:
            pass
    
    # 查找以{开头，以}结尾的JSON对象
    json_pattern = r'\{.*\}'
    match = re.search(json_pattern, text, re.DOTALL)
    if match:
        json_str = match.group(0).strip()
        try:
            json.loads(json_str)
            return json_str
        except json.JSONDecodeError:
            pass
    
    return None

def clean_json_string(json_str: str) -> str:
    """
    清理JSON字符串，移除多余的格式
    
    Args:
        json_str: 原始JSON字符串
        
    Returns:
        清理后的JSON字符串
    """
    if not json_str:
        return json_str
    
    # 移除代码块标记
    json_str = re.sub(r'```json\s*\n?', '', json_str)
    json_str = re.sub(r'```\s*\n?', '', json_str)
    
    # 移除首尾空白
    json_str = json_str.strip()
    
    return json_str

def validate_json_string(json_str: str) -> bool:
    """
    验证JSON字符串是否有效
    
    Args:
        json_str: 要验证的JSON字符串
        
    Returns:
        True如果有效，False如果无效
    """
    try:
        json.loads(json_str)
        return True
    except (json.JSONDecodeError, TypeError):
        return False

def safe_extract_json_with_fallback(text: str, fallback_data: dict) -> dict:
    """
    安全地从字符串中提取JSON，如果失败则返回fallback数据
    
    Args:
        text: 包含JSON的字符串
        fallback_data: 解析失败时的fallback数据
        
    Returns:
        解析出的JSON数据或fallback数据
    """
    import logging
    
    logger = logging.getLogger(__name__)
    
    # 检查是否是错误信息
    if text.startswith("Error:"):
        logger.warning(f"Detected error message in LLM response: {text[:100]}...")
        return fallback_data
    
    # 尝试提取JSON
    json_str = extract_json_from_string(text)
    if json_str:
        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse extracted JSON: {e}")
    
    # 所有尝试都失败，返回fallback数据
    logger.warning(f"Could not extract valid JSON from text: {text[:100]}...")
    return fallback_data 