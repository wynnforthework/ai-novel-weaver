#!/usr/bin/env python3
"""
测试LLM配置修复
"""
import sys
import os
import json

def test_llm_fix():
    """测试LLM配置修复"""
    print("=== 测试LLM配置修复 ===")
    
    # 1. 检查设置文件
    settings_file = "llm_settings.json"
    print(f"\n1. 检查设置文件: {settings_file}")
    
    if os.path.exists(settings_file):
        print("  ✅ 设置文件存在")
        try:
            with open(settings_file, 'r', encoding='utf-8') as f:
                settings = json.load(f)
            
            print(f"  模式: {settings.get('mode')}")
            print(f"  选中提供商: {settings.get('selectedProvider')}")
            print(f"  默认模型: {settings.get('defaultModel')}")
            print(f"  默认URL: {settings.get('defaultUrl')}")
            
            # 检查moonshot配置
            moonshot_config = settings.get('providers', {}).get('moonshot', {})
            if moonshot_config:
                print(f"  Moonshot URL: {moonshot_config.get('url')}")
                print(f"  Moonshot 模型: {moonshot_config.get('model')}")
                print(f"  Moonshot 启用: {moonshot_config.get('enabled')}")
                api_key = moonshot_config.get('apiKey', '')
                if api_key:
                    print(f"  Moonshot API密钥: {api_key[:10]}...{api_key[-4:]}")
                else:
                    print("  ❌ Moonshot API密钥为空")
            else:
                print("  ❌ 未找到Moonshot配置")
                
        except Exception as e:
            print(f"  ❌ 读取设置文件失败: {e}")
    else:
        print("  ❌ 设置文件不存在")
    
    # 2. 测试LLM服务初始化
    print(f"\n2. 测试LLM服务初始化:")
    try:
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        from app.services.llm_service import LLMService, LLMSettings
        from app.api.v1.llm_settings import _load_settings_from_file
        
        # 加载设置
        settings_dict = _load_settings_from_file()
        if settings_dict:
            print("  ✅ 成功加载设置文件")
            llm_settings = LLMSettings(settings_dict)
            print(f"  模式: {llm_settings.mode}")
            print(f"  提供商: {llm_settings.selected_provider}")
            
            # 初始化LLM服务
            llm_service = LLMService(llm_settings)
            print(f"  当前模型: {llm_service.current_model}")
            print(f"  基础URL: {llm_service.base_url}")
            print(f"  API密钥: {'***' if llm_service.api_key else '(空)'}")
            
        else:
            print("  ❌ 无法加载设置文件")
            
    except Exception as e:
        print(f"  ❌ LLM服务初始化失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 3. 测试简单的LLM调用
    print(f"\n3. 测试LLM调用:")
    try:
        if 'llm_service' in locals():
            response = llm_service.generate_text(
                prompt="测试：请回复'连接成功'",
                max_tokens=10
            )
            print(f"  ✅ LLM调用成功: {response}")
        else:
            print("  ❌ LLM服务未初始化")
            
    except Exception as e:
        print(f"  ❌ LLM调用失败: {e}")
        
        # 分析错误类型
        error_str = str(e)
        if "401" in error_str or "Invalid Authentication" in error_str:
            print("  → 这是API密钥认证错误")
            print("  → 请检查moonshot API密钥是否正确")
        elif "404" in error_str:
            print("  → 这是模型不存在错误")
            print("  → 请检查模型名称是否正确")
        elif "timeout" in error_str.lower():
            print("  → 这是网络超时错误")
            print("  → 请检查网络连接")
        else:
            print(f"  → 其他错误: {type(e).__name__}")
    
    print("\n=== 测试完成 ===")

if __name__ == "__main__":
    test_llm_fix()
