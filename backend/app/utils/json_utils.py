"""
JSON工具函数
"""
import json
import re
from typing import Optional

def extract_json_from_string(text: str) -> Optional[str]:
    """
    从字符串中提取JSON对象，处理包含换行符和空白行的内容
    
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
    
    # 首先尝试清理字符串值中的换行符
    cleaned_text = clean_json_string(text)
    
    # 尝试修复包含换行符的JSON
    fixed_text = fix_json_with_newlines(cleaned_text)
    if fixed_text != cleaned_text:
        try:
            json.loads(fixed_text)
            return fixed_text
        except json.JSONDecodeError:
            pass
    
    # 尝试直接解析清理后的字符串
    try:
        json.loads(cleaned_text)
        return cleaned_text
    except json.JSONDecodeError:
        pass
    
    # 尝试直接解析原始字符串
    try:
        json.loads(text.strip())
        return text.strip()
    except json.JSONDecodeError:
        pass
    
    # 尝试处理可能的编码问题
    try:
        # 移除可能的BOM标记
        cleaned_text = text.strip()
        if cleaned_text.startswith('\ufeff'):
            cleaned_text = cleaned_text[1:]
        
        # 尝试解析
        json.loads(cleaned_text)
        return cleaned_text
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
    
    # 查找以{开头，以}结尾的JSON对象 - 使用更精确的匹配
    # 找到第一个{的位置
    start_pos = text.find('{')
    if start_pos != -1:
        # 从第一个{开始，找到匹配的闭合}
        brace_count = 0
        end_pos = start_pos
        for i in range(start_pos, len(text)):
            if text[i] == '{':
                brace_count += 1
            elif text[i] == '}':
                brace_count -= 1
                if brace_count == 0:
                    end_pos = i + 1
                    break
        
        if brace_count == 0 and end_pos > start_pos:
            json_str = text[start_pos:end_pos].strip()
            try:
                json.loads(json_str)
                return json_str
            except json.JSONDecodeError:
                pass
    
    return None

def clean_json_string(json_str: str) -> str:
    """
    清理JSON字符串，移除多余的格式和换行符
    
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

def fix_json_with_newlines(json_str: str) -> str:
    """
    修复包含换行符的JSON字符串
    
    Args:
        json_str: 包含换行符的JSON字符串
        
    Returns:
        修复后的JSON字符串
    """
    if not json_str:
        return json_str
    
    try:
        # 首先尝试直接解析
        json.loads(json_str)
        return json_str
    except json.JSONDecodeError:
        pass
    
    # 如果直接解析失败，尝试修复换行符问题
    try:
        # 使用正则表达式找到所有字符串值
        def fix_string_value(match):
            content = match.group(1)
            # 将换行符替换为空格
            content = re.sub(r'\n\s*', ' ', content)
            # 将多个空格替换为单个空格
            content = re.sub(r'\s+', ' ', content)
            # 转义JSON中的特殊字符
            content = content.replace('\\', '\\\\').replace('"', '\\"')
            return f'"{content}"'
        
        # 匹配JSON字符串值
        pattern = r'"([^"]*(?:\n[^"]*)*)"'
        fixed_json = re.sub(pattern, fix_string_value, json_str, flags=re.DOTALL)
        
        # 验证修复后的JSON是否有效
        json.loads(fixed_json)
        return fixed_json
    except (json.JSONDecodeError, Exception):
        pass
    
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
    
    # 检查是否是截断的响应
    if text and isinstance(text, str):
        # 检查JSON是否完整（以}结尾）
        if text.strip().endswith('"}'):
            logger.info("JSON appears to be complete")
        elif text.strip().endswith('"'):
            logger.warning("JSON appears to be truncated (ends with quote)")
        elif text.strip().endswith('}'):
            logger.info("JSON appears to be complete")
        else:
            logger.warning("JSON appears to be truncated or malformed")
    
    # 尝试提取JSON - 增加重试机制
    json_str = None
    max_retries = 3
    
    for attempt in range(max_retries):
        try:
            logger.info(f"Attempt {attempt + 1}: Extracting JSON from text...")
            json_str = extract_json_from_string(text)
            if json_str:
                logger.info(f"Attempt {attempt + 1}: JSON string extracted, now parsing...")
                parsed_data = json.loads(json_str)
                logger.info(f"Successfully extracted and parsed JSON on attempt {attempt + 1}")
                break
            else:
                logger.warning(f"Failed to extract JSON string on attempt {attempt + 1}")
                # 如果是第一次尝试失败，尝试清理文本
                if attempt == 0:
                    # 移除可能的错误信息前缀
                    cleaned_text = text
                    error_prefixes = ["Error:", "Failed:", "Exception:", "Traceback:"]
                    for prefix in error_prefixes:
                        if cleaned_text.startswith(prefix):
                            cleaned_text = cleaned_text[len(prefix):].strip()
                    if cleaned_text != text:
                        text = cleaned_text
                        logger.info("Cleaned error prefixes from text")
                continue
        except json.JSONDecodeError as e:
            logger.warning(f"JSON decode error on attempt {attempt + 1}: {e}")
            if attempt == max_retries - 1:
                break
            continue
        except Exception as e:
            logger.warning(f"Unexpected error on attempt {attempt + 1}: {e}")
            if attempt == max_retries - 1:
                break
            continue
    
    if json_str and 'parsed_data' in locals():
        try:
            # 如果解析成功，进一步清理字符串值中的换行符
            if isinstance(parsed_data, dict):
                for key, value in parsed_data.items():
                    if isinstance(value, str):
                        # 清理字符串值中的换行符和空白行
                        cleaned_value = re.sub(r'\n\s*\n', '\n', value)  # 多个换行符替换为单个
                        cleaned_value = re.sub(r'^\s+|\s+$', '', cleaned_value, flags=re.MULTILINE)  # 移除行首行尾空白
                        cleaned_value = re.sub(r'[ \t]+', ' ', cleaned_value)  # 连续空白替换为单个空格
                        parsed_data[key] = cleaned_value
            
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
                
                # 检查content字段是否被截断
                if "content" in parsed_data:
                    content = parsed_data["content"]
                    
                    # 如果content是列表，将其合并为字符串
                    if isinstance(content, list):
                        logger.info("Content is a list, converting to string")
                        content = "\n".join(str(item) for item in content)
                        parsed_data["content"] = content
                    
                    # 如果content是字符串，检查是否被截断
                    if isinstance(content, str):
                        # 检查是否以不完整的句子结尾
                        incomplete_endings = [
                            "，", "。", "！", "？", "；", "：", "…", "——", "—", "-"
                        ]
                        if any(content.endswith(ending) for ending in incomplete_endings):
                            logger.warning("Content appears to be truncated")
                            # 尝试补全内容
                            if content.endswith("，"):
                                content += "故事继续展开。"
                            elif content.endswith("。"):
                                # 内容看起来完整
                                pass
                            else:
                                content += "。"
                            parsed_data["content"] = content
                
                return parsed_data
            else:
                logger.warning("Extracted JSON is not a dictionary")
                return fallback_data
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse extracted JSON: {e}")
    
    # 所有尝试都失败，返回fallback数据
    logger.warning(f"Could not extract valid JSON from text: {text[:100]}...")
    return fallback_data 