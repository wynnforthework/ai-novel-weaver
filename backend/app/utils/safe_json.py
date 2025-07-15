#!/usr/bin/env python3
"""
安全的JSON解析工具
"""
import json
from typing import Any, Dict, Union, Optional

def safe_json_loads(data: Any) -> Dict[str, Any]:
    """
    安全地解析JSON数据，处理各种数据类型
    
    Args:
        data: 可能是字符串、字典或其他类型的数据
        
    Returns:
        Dict[str, Any]: 解析后的字典，如果解析失败返回包含原始数据的字典
    """
    # 如果已经是字典，直接返回
    if isinstance(data, dict):
        return data
    
    # 如果是字符串，尝试解析JSON
    if isinstance(data, str):
        try:
            result = json.loads(data)
            # 确保返回的是字典
            if isinstance(result, dict):
                return result
            else:
                return {"content": result}
        except json.JSONDecodeError:
            return {"content": data}
    
    # 如果是其他类型，转换为字符串后处理
    if data is not None:
        try:
            str_data = str(data)
            result = json.loads(str_data)
            if isinstance(result, dict):
                return result
            else:
                return {"content": result}
        except (json.JSONDecodeError, TypeError):
            return {"content": str_data}
    
    # 如果是None或空值
    return {}

def safe_json_dumps(data: Any, **kwargs) -> str:
    """
    安全地序列化JSON数据
    
    Args:
        data: 要序列化的数据
        **kwargs: json.dumps的其他参数
        
    Returns:
        str: JSON字符串
    """
    try:
        return json.dumps(data, ensure_ascii=False, **kwargs)
    except (TypeError, ValueError) as e:
        # 如果序列化失败，返回错误信息
        return json.dumps({"error": f"JSON serialization failed: {str(e)}"}, ensure_ascii=False)

def extract_json_from_response(response: str) -> Optional[Dict[str, Any]]:
    """
    从LLM响应中提取JSON数据
    
    Args:
        response: LLM的响应文本
        
    Returns:
        Optional[Dict[str, Any]]: 提取的JSON数据，如果提取失败返回None
    """
    if not response:
        return None
    
    # 尝试从markdown代码块中提取
    import re
    match = re.search(r"```json\s*(\{.*?\})\s*```", response, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass
    
    # 尝试找到第一个完整的JSON对象
    try:
        start = response.find('{')
        if start == -1:
            return None
        
        # 找到匹配的右括号
        brace_count = 0
        end = start
        for i in range(start, len(response)):
            if response[i] == '{':
                brace_count += 1
            elif response[i] == '}':
                brace_count -= 1
                if brace_count == 0:
                    end = i + 1
                    break
        
        if brace_count == 0:
            json_str = response[start:end]
            return json.loads(json_str)
    except (json.JSONDecodeError, ValueError):
        pass
    
    return None 