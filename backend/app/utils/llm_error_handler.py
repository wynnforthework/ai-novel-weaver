"""
LLM错误处理工具
用于检查和处理LLM服务返回的错误信息
"""
import logging

logger = logging.getLogger(__name__)

def check_llm_response_for_errors(response_str: str, raise_on_fatal: bool = True) -> bool:
    """
    检查LLM响应是否包含错误信息
    
    Args:
        response_str: LLM返回的响应字符串
        raise_on_fatal: 是否在遇到致命错误时抛出异常
        
    Returns:
        bool: 如果包含错误返回True，否则返回False
        
    Raises:
        Exception: 当遇到致命错误且raise_on_fatal=True时
    """
    if not response_str or not response_str.startswith("Error:"):
        return False
    
    logger.error(f"LLM返回错误: {response_str}")
    
    # 定义致命错误类型
    fatal_errors = [
        "Invalid API key",
        "Insufficient API credits", 
        "Access denied",
        "incorrect_api_key",
        "unauthorized"
    ]
    
    # 检查是否是致命错误
    is_fatal = any(error_type in response_str for error_type in fatal_errors)
    
    if is_fatal and raise_on_fatal:
        raise Exception(f"LLM服务致命错误: {response_str}")
    
    return True

def get_error_fallback_message(response_str: str, context: str = "") -> str:
    """
    根据错误类型生成合适的fallback消息
    
    Args:
        response_str: LLM返回的错误响应
        context: 错误发生的上下文（如"章节生成"、"配置创建"等）
        
    Returns:
        str: 用户友好的错误消息
    """
    if "Invalid API key" in response_str or "incorrect_api_key" in response_str.lower():
        return f"{context}失败：API密钥错误，请检查配置"
    elif "Insufficient API credits" in response_str:
        return f"{context}失败：API余额不足，请充值后重试"
    elif "Access denied" in response_str or "forbidden" in response_str.lower():
        return f"{context}失败：API权限不足，请检查配置"
    elif "rate limit" in response_str.lower():
        return f"{context}失败：API速率限制，请稍后重试"
    elif "timeout" in response_str.lower():
        return f"{context}失败：请求超时，请检查网络连接后重试"
    else:
        return f"{context}失败，请重试。错误信息：{response_str}"

def is_fatal_error(response_str: str) -> bool:
    """
    判断是否是致命错误（需要立即停止流程的错误）
    
    Args:
        response_str: LLM返回的响应字符串
        
    Returns:
        bool: 如果是致命错误返回True
    """
    if not response_str or not response_str.startswith("Error:"):
        return False
    
    fatal_errors = [
        "Invalid API key",
        "Insufficient API credits", 
        "Access denied",
        "incorrect_api_key",
        "unauthorized",
        "forbidden"
    ]
    
    return any(error_type in response_str for error_type in fatal_errors)
