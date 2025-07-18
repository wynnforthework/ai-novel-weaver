#!/usr/bin/env python3
"""
创建角色表
"""

import sqlite3
import os

def create_characters_table():
    """创建角色表"""
    db_path = "novel_database.db"
    
    if not os.path.exists(db_path):
        print(f"❌ 数据库文件不存在: {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 检查characters表是否存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='characters'")
        if cursor.fetchone():
            print("✅ characters表已存在")
            
            # 检查列
            cursor.execute("PRAGMA table_info(characters)")
            columns = [row[1] for row in cursor.fetchall()]
            print(f"当前列: {columns}")
            
            # 添加缺失的列
            if 'created_at' not in columns:
                cursor.execute("ALTER TABLE characters ADD COLUMN created_at DATETIME DEFAULT CURRENT_TIMESTAMP")
                print("✅ 添加created_at列")
            
            if 'updated_at' not in columns:
                cursor.execute("ALTER TABLE characters ADD COLUMN updated_at DATETIME DEFAULT CURRENT_TIMESTAMP")
                print("✅ 添加updated_at列")
        else:
            print("创建characters表...")
            cursor.execute("""
                CREATE TABLE characters (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    novel_id INTEGER NOT NULL,
                    name VARCHAR NOT NULL,
                    role VARCHAR DEFAULT 'supporting',
                    description TEXT,
                    importance INTEGER DEFAULT 5,
                    age VARCHAR,
                    gender VARCHAR,
                    occupation VARCHAR,
                    background TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (novel_id) REFERENCES novels (id)
                )
            """)
            print("✅ characters表创建成功")
        
        # 创建索引
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_characters_novel_id ON characters(novel_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_characters_name ON characters(name)")
        
        conn.commit()
        conn.close()
        
        print("✅ 角色表设置完成！")
        return True
        
    except Exception as e:
        print(f"❌ 创建表时出错: {e}")
        return False

if __name__ == "__main__":
    print("开始设置角色表...")
    success = create_characters_table()
    if success:
        print("✅ 设置完成！")
    else:
        print("❌ 设置失败！") 