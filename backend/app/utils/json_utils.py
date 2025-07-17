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
    
    # 查找常见的LLM前缀后面的JSON对象
    common_prefixes = [
        r'Here is the JSON object with the generated chapter content:',
        r'Here is the chapter I generated, following your detailed requirements:',
        r'Here is the JSON object:',
        r'Here is the requested JSON:',
        r'Here\'s the JSON:',
        r'The JSON object is:',
        r'Generated JSON:',
        r'JSON response:',
        r'Here is the JSON output for the chapter:'
    ]
    
    for prefix in common_prefixes:
        # 尝试移除前缀并解析
        if prefix in text:
            try:
                # 分割文本并获取后半部分
                _, json_part = text.split(prefix, 1)
                json_part = json_part.strip()
                # 如果后半部分以{开头，尝试解析
                if json_part.startswith('{'):
                    # 找到匹配的闭合括号
                    open_braces = 0
                    end_pos = 0
                    for i, char in enumerate(json_part):
                        if char == '{':
                            open_braces += 1
                        elif char == '}':
                            open_braces -= 1
                            if open_braces == 0:
                                end_pos = i + 1
                                break
                    
                    if end_pos > 0:
                        potential_json = json_part[:end_pos]
                        try:
                            json.loads(potential_json)
                            return potential_json
                        except json.JSONDecodeError:
                            pass
            except (ValueError, IndexError):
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
    if text and isinstance(text, str) and text.startswith("Error:"):
        logger.warning(f"Detected error message in LLM response: {text[:100]}...")
        return fallback_data
    
    # 检查输入是否为空
    if not text or not isinstance(text, str):
        logger.warning("Empty or non-string input received")
        return fallback_data

    logger.warning(f"raw_json: {text}")
    
    # 尝试提取JSON
    json_str = extract_json_from_string(text)
    if json_str:
        try:
            parsed_data = json.loads(json_str)
            logger.info("Successfully extracted and parsed JSON")
            
            # 验证解析出的数据是否包含必要的字段
            if isinstance(parsed_data, dict):
                # 检查是否有缺失的关键字段
                missing_keys = [key for key in fallback_data.keys() if key not in parsed_data]
                if missing_keys:
                    logger.warning(f"Extracted JSON is missing keys: {missing_keys}")
                    # 补充缺失的字段
                    for key in missing_keys:
                        parsed_data[key] = fallback_data[key]
                    logger.info("Added missing keys from fallback data")
                
                return parsed_data
            else:
                logger.warning("Extracted JSON is not a dictionary")
                return fallback_data
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse extracted JSON: {e}")
    
    # 所有尝试都失败，返回fallback数据
    logger.warning(f"Could not extract valid JSON from text: {text[:100]}...")
    return fallback_data 