#!/usr/bin/env python3
"""
测试新的默认配置
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.db.session import SessionLocal
from app.db.models.novel import Novel
from app.crud.novel import create_novel
from app.schemas.novel import NovelCreate

def test_new_defaults():
    db = SessionLocal()
    try:
        # 测试创建小说时的默认配置
        novel_data = NovelCreate(
            title="测试小说",
            high_level_concept="测试概念"
        )
        
        new_novel = create_novel(db, novel_data)
        db.commit()
        
        print("=== 新创建小说的默认配置 ===")
        print(f"目标字数: {new_novel.config.get('target_word_count')}")
        print(f"每章最少字数: {new_novel.config.get('word_count_min')}")
        print(f"每章最多字数: {new_novel.config.get('word_count_max')}")
        print(f"每段章节数: {new_novel.config.get('chapters_per_arc')}")
        print(f"语言: {new_novel.config.get('language')}")
        
        # 验证是否符合要求
        assert new_novel.config.get('target_word_count') == 1000000, "目标字数应该是1000000"
        assert new_novel.config.get('word_count_min') == 2000, "每章最少字数应该是2000"
        assert new_novel.config.get('word_count_max') == 4000, "每章最多字数应该是4000"
        assert new_novel.config.get('chapters_per_arc') == 10, "每段章节数应该是10"
        
        print("\n✅ 所有默认配置都符合要求！")
        
        # 清理测试数据
        db.delete(new_novel)
        db.commit()
        
    except Exception as e:
        print(f"测试失败: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    test_new_defaults() 