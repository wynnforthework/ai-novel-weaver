#!/usr/bin/env python3
"""
测试LLM错误处理机制
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.utils.llm_error_handler import check_llm_response_for_errors, is_fatal_error, get_error_fallback_message

def test_error_detection():
    """测试错误检测功能"""
    print("=== 测试LLM错误检测 ===")
    
    # 测试正常响应
    normal_response = "这是一个正常的LLM响应"
    print(f"\n1. 正常响应: {normal_response}")
    print(f"   包含错误: {check_llm_response_for_errors(normal_response, raise_on_fatal=False)}")
    print(f"   是致命错误: {is_fatal_error(normal_response)}")
    
    # 测试401错误
    auth_error = "Error: Invalid API key. Please check your API key configuration. Details: Error code: 401 - {'error': {'message': 'Incorrect API key provided', 'type': 'incorrect_api_key_error'}}"
    print(f"\n2. 认证错误: {auth_error[:100]}...")
    print(f"   包含错误: {check_llm_response_for_errors(auth_error, raise_on_fatal=False)}")
    print(f"   是致命错误: {is_fatal_error(auth_error)}")
    print(f"   Fallback消息: {get_error_fallback_message(auth_error, '章节生成')}")
    
    # 测试402错误
    credit_error = "Error: Insufficient API credits. Please add more credits to your account."
    print(f"\n3. 余额不足错误: {credit_error}")
    print(f"   包含错误: {check_llm_response_for_errors(credit_error, raise_on_fatal=False)}")
    print(f"   是致命错误: {is_fatal_error(credit_error)}")
    print(f"   Fallback消息: {get_error_fallback_message(credit_error, '配置生成')}")
    
    # 测试429错误
    rate_error = "Error: API rate limit exceeded. Please try again later."
    print(f"\n4. 速率限制错误: {rate_error}")
    print(f"   包含错误: {check_llm_response_for_errors(rate_error, raise_on_fatal=False)}")
    print(f"   是致命错误: {is_fatal_error(rate_error)}")
    print(f"   Fallback消息: {get_error_fallback_message(rate_error, '内容生成')}")
    
    # 测试致命错误异常抛出
    print(f"\n5. 测试致命错误异常抛出:")
    try:
        check_llm_response_for_errors(auth_error, raise_on_fatal=True)
        print("   ❌ 应该抛出异常但没有")
    except Exception as e:
        print(f"   ✅ 正确抛出异常: {str(e)[:100]}...")
    
    print("\n=== 测试完成 ===")

if __name__ == "__main__":
    test_error_detection()
