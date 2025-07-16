#!/usr/bin/env python3
"""
测试集中化配置管理功能
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.config_manager import (
    get_config_manager,
    get_default_novel_config,
    get_language,
    get_target_word_count,
    get_chapters_per_arc,
    get_chapter_word_count_min,
    get_chapter_word_count_max
)

def test_config_manager():
    """测试配置管理器功能"""
    print("=== 测试集中化配置管理 ===")
    
    # 1. 测试默认配置
    print("\n1. 默认配置:")
    default_config = get_default_novel_config()
    for key, value in default_config.items():
        print(f"  {key}: {value}")
    
    # 2. 测试便捷函数
    print("\n2. 便捷函数测试:")
    print(f"  语言: {get_language()}")
    print(f"  目标字数: {get_target_word_count()}")
    print(f"  每段章节数: {get_chapters_per_arc()}")
    print(f"  章节最少字数: {get_chapter_word_count_min()}")
    print(f"  章节最多字数: {get_chapter_word_count_max()}")
    
    # 3. 测试配置更新
    print("\n3. 配置更新测试:")
    config_manager = get_config_manager()
    config_manager.update_config(
        word_count_min=1500,
        word_count_max=4000,
        chapters_per_arc=8
    )
    
    print("  更新后的配置:")
    updated_config = get_default_novel_config()
    for key, value in updated_config.items():
        print(f"    {key}: {value}")
    
    # 4. 验证更新是否生效
    print("\n4. 验证更新:")
    assert get_chapter_word_count_min() == 1500, "章节最少字数更新失败"
    assert get_chapter_word_count_max() == 4000, "章节最多字数更新失败"
    assert get_chapters_per_arc() == 8, "每段章节数更新失败"
    print("  ✅ 所有配置更新验证通过")
    
    # 5. 测试单例模式
    print("\n5. 单例模式测试:")
    config_manager2 = get_config_manager()
    assert config_manager is config_manager2, "单例模式失效"
    print("  ✅ 单例模式验证通过")
    
    print("\n=== 所有测试通过 ===")

if __name__ == "__main__":
    test_config_manager() 