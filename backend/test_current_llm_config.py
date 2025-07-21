#!/usr/bin/env python3
"""
测试当前LLM配置
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_current_llm_config():
    """测试当前LLM配置"""
    print("=== 测试当前LLM配置 ===")
    
    # 1. 测试auto_novel.py中的LLM服务
    print("\n1. 测试auto_novel.py中的LLM服务:")
    try:
        from app.api.v1.auto_novel import get_llm_service
        llm_service = get_llm_service()
        print(f"  Base URL: {llm_service.base_url}")
        print(f"  Current Model: {llm_service.current_model}")
        print(f"  Settings Provider: {llm_service.settings.selected_provider}")
        
        if 'moonlight' in llm_service.base_url:
            print(f"  ✅ 使用Moonlight配置")
        elif 'openrouter' in llm_service.base_url:
            print(f"  ❌ 仍在使用OpenRouter配置")
        else:
            print(f"  ⚠️ 使用其他配置")
            
    except Exception as e:
        print(f"  ❌ 测试失败: {e}")
    
    # 2. 测试全局LLM服务
    print("\n2. 测试全局LLM服务:")
    try:
        from app.services.llm_service import get_llm_service_with_settings
        global_service = get_llm_service_with_settings()
        print(f"  Base URL: {global_service.base_url}")
        print(f"  Current Model: {global_service.current_model}")
        print(f"  Settings Provider: {global_service.settings.selected_provider}")
        
        if 'moonlight' in global_service.base_url:
            print(f"  ✅ 使用Moonlight配置")
        elif 'openrouter' in global_service.base_url:
            print(f"  ❌ 仍在使用OpenRouter配置")
        else:
            print(f"  ⚠️ 使用其他配置")
            
    except Exception as e:
        print(f"  ❌ 测试失败: {e}")
    
    # 3. 测试当前设置状态
    print("\n3. 测试当前设置状态:")
    try:
        from app.api.v1.llm_settings import get_current_llm_settings
        current_settings = get_current_llm_settings()
        
        if current_settings:
            print(f"  当前设置存在:")
            print(f"    模式: {current_settings.mode}")
            print(f"    选中提供商: {current_settings.selected_provider}")
            print(f"    Moonlight配置: {current_settings.providers.get('moonlight', 'NOT_FOUND')}")
        else:
            print(f"  ❌ 当前设置为空，将使用默认设置")
            
    except Exception as e:
        print(f"  ❌ 测试失败: {e}")
    
    print("\n=== 测试完成 ===")
    print("如果仍显示OpenRouter，请确保:")
    print("1. 前端已保存moonlight设置")
    print("2. 后端服务已重启")
    print("3. 没有其他地方缓存了旧的LLM服务实例")

if __name__ == "__main__":
    test_current_llm_config()
