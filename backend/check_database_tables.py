#!/usr/bin/env python3
"""
检查数据库表结构
"""

import sqlite3
import os

def check_database_tables():
    """检查数据库表结构"""
    db_path = "novel_database.db"
    
    if not os.path.exists(db_path):
        print(f"❌ 数据库文件不存在: {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 获取所有表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        print(f"数据库中的所有表: {tables}")
        
        # 检查characters表
        if 'characters' in tables:
            print("\n=== characters表结构 ===")
            cursor.execute("PRAGMA table_info(characters)")
            columns = cursor.fetchall()
            for col in columns:
                print(f"  {col[1]} ({col[2]}) - {'NOT NULL' if col[3] else 'NULL'} - 默认值: {col[4]}")
        else:
            print("\n❌ characters表不存在")
        
        # 检查novels表
        if 'novels' in tables:
            print("\n=== novels表结构 ===")
            cursor.execute("PRAGMA table_info(novels)")
            columns = cursor.fetchall()
            for col in columns:
                print(f"  {col[1]} ({col[2]}) - {'NOT NULL' if col[3] else 'NULL'} - 默认值: {col[4]}")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ 检查数据库时出错: {e}")
        return False

if __name__ == "__main__":
    print("检查数据库表结构...")
    check_database_tables() 