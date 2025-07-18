#!/usr/bin/env python3
"""
使用SQLAlchemy创建角色表
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.db.session import engine
from app.models.character import Character

def create_characters_table():
    """创建角色表"""
    try:
        print("创建角色表...")
        Character.__table__.create(engine, checkfirst=True)
        print("✅ 角色表创建成功")
        return True
    except Exception as e:
        print(f"❌ 创建角色表失败: {e}")
        return False

if __name__ == "__main__":
    print("开始创建角色表...")
    success = create_characters_table()
    if success:
        print("✅ 角色表创建完成！")
    else:
        print("❌ 角色表创建失败！") 