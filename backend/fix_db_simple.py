#!/usr/bin/env python3
"""
简单修复数据库架构
"""
import sys
sys.path.append('.')

from app.db.session import SessionLocal
from sqlalchemy import text

def fix_database():
    print("=== 修复数据库架构 ===")
    
    db = SessionLocal()
    
    try:
        # 检查volumes表的当前列
        result = db.execute(text("PRAGMA table_info(volumes)"))
        columns = [row[1] for row in result.fetchall()]
        
        print(f"当前volumes表的列: {columns}")
        
        # 添加order列（如果不存在）
        if 'order' not in columns:
            print("添加'order'列到volumes表...")
            db.execute(text("ALTER TABLE volumes ADD COLUMN 'order' INTEGER"))
            print("✅ 成功添加'order'列到volumes表")
        else:
            print("'order'列已存在于volumes表中")
        
        # 添加blueprint列（如果不存在）
        if 'blueprint' not in columns:
            print("添加'blueprint'列到volumes表...")
            db.execute(text("ALTER TABLE volumes ADD COLUMN 'blueprint' TEXT"))
            print("✅ 成功添加'blueprint'列到volumes表")
        else:
            print("'blueprint'列已存在于volumes表中")
        
        # 提交更改
        db.commit()
        print("✅ 数据库架构更新成功！")
        
    except Exception as e:
        print(f"❌ 更新数据库架构时出错: {e}")
        db.rollback()
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    fix_database() 