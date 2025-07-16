#!/usr/bin/env python3
"""
直接修复数据库架构
"""
import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def fix_database_directly():
    """直接修复数据库架构"""
    try:
        # 导入必要的模块
        from app.db.session import SessionLocal
        from sqlalchemy import text
        
        print("=== 直接修复数据库架构 ===")
        
        # 创建数据库会话
        db = SessionLocal()
        
        try:
            changes_made = []
            
            # 检查volumes表的当前列
            result = db.execute(text("PRAGMA table_info(volumes)"))
            columns = [row[1] for row in result.fetchall()]
            
            print(f"当前volumes表的列: {columns}")
            
            # 添加order列（如果不存在）
            if 'order' not in columns:
                print("添加'order'列到volumes表...")
                db.execute(text("ALTER TABLE volumes ADD COLUMN 'order' INTEGER"))
                changes_made.append("Added 'order' column to volumes table")
                print("✅ 成功添加'order'列到volumes表")
            else:
                print("'order'列已存在于volumes表中")
            
            # 添加blueprint列（如果不存在）
            if 'blueprint' not in columns:
                print("添加'blueprint'列到volumes表...")
                db.execute(text("ALTER TABLE volumes ADD COLUMN 'blueprint' TEXT"))
                changes_made.append("Added 'blueprint' column to volumes table")
                print("✅ 成功添加'blueprint'列到volumes表")
            else:
                print("'blueprint'列已存在于volumes表中")

            # 检查arcs表的当前列
            result = db.execute(text("PRAGMA table_info(arcs)"))
            arc_columns = [row[1] for row in result.fetchall()]
            print(f"当前arcs表的列: {arc_columns}")
            
            # 添加order列（如果不存在）
            if 'order' not in arc_columns:
                print("添加'order'列到arcs表...")
                db.execute(text("ALTER TABLE arcs ADD COLUMN 'order' INTEGER"))
                changes_made.append("Added 'order' column to arcs table")
                print("✅ 成功添加'order'列到arcs表")
            else:
                print("'order'列已存在于arcs表中")

            # 检查chapters表的当前列
            result = db.execute(text("PRAGMA table_info(chapters)"))
            chapter_columns = [row[1] for row in result.fetchall()]
            print(f"当前chapters表的列: {chapter_columns}")
            
            # 添加order列（如果不存在）
            if 'order' not in chapter_columns:
                print("添加'order'列到chapters表...")
                db.execute(text("ALTER TABLE chapters ADD COLUMN 'order' INTEGER"))
                changes_made.append("Added 'order' column to chapters table")
                print("✅ 成功添加'order'列到chapters表")
            else:
                print("'order'列已存在于chapters表中")

            # 为现有记录设置默认的order值
            print("为现有记录设置默认order值...")
            
            # 为volumes设置order值
            db.execute(text("UPDATE volumes SET \"order\" = id WHERE \"order\" IS NULL"))
            print("✅ 为volumes设置了默认order值")
            
            # 为arcs设置order值
            db.execute(text("UPDATE arcs SET \"order\" = id WHERE \"order\" IS NULL"))
            print("✅ 为arcs设置了默认order值")
            
            # 为chapters设置order值
            db.execute(text("UPDATE chapters SET \"order\" = id WHERE \"order\" IS NULL"))
            print("✅ 为chapters设置了默认order值")

            # 提交更改
            db.commit()
            print("✅ 数据库架构更新成功！")
            print(f"更改: {changes_made}")
            
            return True
            
        except Exception as e:
            print(f"❌ 更新数据库架构时出错: {e}")
            db.rollback()
            import traceback
            traceback.print_exc()
            return False
        finally:
            db.close()
            
    except ImportError as e:
        print(f"❌ 导入模块时出错: {e}")
        print("请确保在正确的环境中运行此脚本")
        return False
    except Exception as e:
        print(f"❌ 脚本执行时出错: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = fix_database_directly()
    if success:
        print("\n🎉 数据库架构修复完成！现在可以重新启动应用程序了。")
    else:
        print("\n❌ 数据库架构修复失败。") 