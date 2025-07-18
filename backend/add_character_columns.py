#!/usr/bin/env python3
"""
添加角色表的缺失列
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.db.session import engine
from sqlalchemy import text

def add_character_columns():
    """添加角色表的created_at和updated_at列"""
    try:
        with engine.connect() as conn:
            # 检查列是否存在
            result = conn.execute(text("PRAGMA table_info(characters)"))
            columns = [row[1] for row in result.fetchall()]
            
            print(f"当前characters表的列: {columns}")
            
            # 添加created_at列（如果不存在）
            if 'created_at' not in columns:
                print("添加created_at列...")
                conn.execute(text("ALTER TABLE characters ADD COLUMN created_at DATETIME DEFAULT CURRENT_TIMESTAMP"))
                conn.commit()
                print("✅ created_at列添加成功")
            else:
                print("✅ created_at列已存在")
            
            # 添加updated_at列（如果不存在）
            if 'updated_at' not in columns:
                print("添加updated_at列...")
                conn.execute(text("ALTER TABLE characters ADD COLUMN updated_at DATETIME DEFAULT CURRENT_TIMESTAMP"))
                conn.commit()
                print("✅ updated_at列添加成功")
            else:
                print("✅ updated_at列已存在")
            
            # 验证列是否添加成功
            result = conn.execute(text("PRAGMA table_info(characters)"))
            columns = [row[1] for row in result.fetchall()]
            print(f"更新后characters表的列: {columns}")
            
    except Exception as e:
        print(f"❌ 添加列时出错: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("开始添加角色表的缺失列...")
    success = add_character_columns()
    if success:
        print("✅ 所有列添加完成！")
    else:
        print("❌ 添加列失败！") 