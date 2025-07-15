#!/usr/bin/env python3
"""
测试配置更新功能
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.db.session import SessionLocal
from app.db.models.novel import Novel
from sqlalchemy.orm.attributes import flag_modified

def test_config_update():
    db = SessionLocal()
    try:
        # 获取小说
        novel = db.query(Novel).filter(Novel.id == 1).first()
        if not novel:
            print("未找到小说 ID=1")
            return
        
        print(f"更新前的配置: {novel.config}")
        
        # 更新配置
        config = novel.config or {}
        config.update({
            "target_word_count": 200000,
            "word_count_min": 800,
            "word_count_max": 1200,
            "language": "Chinese",
            "chapters_per_arc": 8
        })
        
        novel.config = config
        flag_modified(novel, 'config')
        db.commit()
        
        print(f"更新后的配置: {novel.config}")
        print(f"chapters_per_arc: {novel.config.get('chapters_per_arc')}")
        
        # 验证更新是否成功
        db.refresh(novel)
        print(f"刷新后的配置: {novel.config}")
        print(f"刷新后的chapters_per_arc: {novel.config.get('chapters_per_arc')}")
        
    except Exception as e:
        print(f"测试失败: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    test_config_update() 