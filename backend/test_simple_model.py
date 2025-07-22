#!/usr/bin/env python3
"""
简单测试模型选择
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_simple_model():
    """简单测试模型选择"""
    print("=== 简单测试模型选择 ===")
    
    try:
        from app.api.v1.auto_novel import get_llm_service
        llm_service = get_llm_service()
        
        print(f"当前模型: {llm_service.current_model}")
        print(f"模式: {llm_service.settings.mode}")
        print(f"任务特定: {llm_service.settings.task_specific}")
        
        # 直接测试_select_model_for_task
        selected_model = llm_service._select_model_for_task(None)
        print(f"选择的模型: {selected_model}")
        
        if selected_model == llm_service.current_model:
            print("✅ 模型选择正确")
        else:
            print(f"❌ 模型选择错误，期望: {llm_service.current_model}, 实际: {selected_model}")
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_simple_model()
