#!/usr/bin/env python3
"""
修复角色表结构
"""

import sqlite3
import os

def fix_character_table():
    """修复角色表结构"""
    db_path = "novel_database.db"
    
    if not os.path.exists(db_path):
        print(f"❌ 数据库文件不存在: {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 检查characters表是否存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='characters'")
        if not cursor.fetchone():
            print("❌ characters表不存在，需要先创建")
            return False
        
        # 检查当前列
        cursor.execute("PRAGMA table_info(characters)")
        columns = [row[1] for row in cursor.fetchall()]
        print(f"当前characters表的列: {columns}")
        
        # 添加缺失的列
        if 'created_at' not in columns:
            print("添加created_at列...")
            cursor.execute("ALTER TABLE characters ADD COLUMN created_at DATETIME DEFAULT CURRENT_TIMESTAMP")
            print("✅ created_at列添加成功")
        
        if 'updated_at' not in columns:
            print("添加updated_at列...")
            cursor.execute("ALTER TABLE characters ADD COLUMN updated_at DATETIME DEFAULT CURRENT_TIMESTAMP")
            print("✅ updated_at列添加成功")
        
        # 验证结果
        cursor.execute("PRAGMA table_info(characters)")
        columns = [row[1] for row in cursor.fetchall()]
        print(f"修复后characters表的列: {columns}")
        
        conn.commit()
        conn.close()
        
        print("✅ 角色表结构修复完成！")
        return True
        
    except Exception as e:
        print(f"❌ 修复表结构时出错: {e}")
        return False

if __name__ == "__main__":
    print("开始修复角色表结构...")
    success = fix_character_table()
    if success:
        print("✅ 修复完成！")
    else:
        print("❌ 修复失败！") 