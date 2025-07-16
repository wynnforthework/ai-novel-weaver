#!/usr/bin/env python3
"""
简单的配置管理测试
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_basic_config():
    """测试基本配置功能"""
    print("=== 测试集中化配置管理 ===")
    
    try:
        # 导入配置管理器
        from app.core.config_manager import get_default_novel_config
        
        # 获取默认配置
        config = get_default_novel_config()
        
        print("\n默认配置:")
        for key, value in config.items():
            print(f"  {key}: {value}")
        
        # 验证关键配置项
        expected_keys = [
            "language", "target_word_count", "chapters_per_arc",
            "word_count_min", "word_count_max", "auto_novel_chapter_word_count"
        ]
        
        for key in expected_keys:
            if key in config:
                print(f"  ✅ {key}: {config[key]}")
            else:
                print(f"  ❌ 缺少配置项: {key}")
        
        print("\n=== 配置管理测试完成 ===")
        
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_basic_config() 