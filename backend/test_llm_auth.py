#!/usr/bin/env python3
"""
测试LLM认证配置
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_llm_auth():
    """测试LLM认证配置"""
    print("=== 测试LLM认证配置 ===")
    
    try:
        import os
        os.chdir(os.path.dirname(os.path.abspath(__file__)))

        from app.services.llm_service import LLMService
        from app.core.config import get_settings
        
        settings = get_settings()
        llm_service = LLMService(settings)
        
        print(f"当前模式: {llm_service.settings.mode}")
        print(f"当前提供商: {llm_service.settings.selected_provider}")
        print(f"当前模型: {llm_service.current_model}")
        print(f"基础URL: {llm_service.base_url}")
        
        # 检查API密钥
        if hasattr(llm_service, 'api_key') and llm_service.api_key:
            print(f"API密钥: {llm_service.api_key[:10]}...{llm_service.api_key[-4:]}")
        else:
            print("❌ 未找到API密钥")
        
        # 测试简单的LLM调用
        print("\n测试LLM调用...")
        try:
            response = llm_service.generate_text(
                prompt="测试：请回复'连接成功'",
                max_tokens=10
            )
            print(f"✅ LLM调用成功: {response}")
        except Exception as e:
            print(f"❌ LLM调用失败: {e}")
            
            # 检查具体错误类型
            if "401" in str(e) or "Invalid Authentication" in str(e):
                print("  → 这是API密钥认证错误")
                print("  → 请检查MOONSHOT_API_KEY环境变量")
            elif "404" in str(e):
                print("  → 这是模型不存在错误")
                print("  → 请检查模型名称配置")
            else:
                print(f"  → 其他错误: {type(e).__name__}")
        
    except Exception as e:
        print(f"❌ 初始化LLM服务失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_llm_auth()
