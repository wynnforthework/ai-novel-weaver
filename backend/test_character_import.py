#!/usr/bin/env python3
"""
测试角色模型导入
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

def test_character_import():
    """测试角色模型导入"""
    try:
        print("导入角色模型...")
        from app.models.character import Character
        print("✅ 角色模型导入成功")
        
        print("导入角色CRUD...")
        from app.crud import character as character_crud
        print("✅ 角色CRUD导入成功")
        
        print("导入角色schema...")
        from app.schemas.character import Character as CharacterSchema
        print("✅ 角色schema导入成功")
        
        print("导入数据库session...")
        from app.db.session import SessionLocal
        print("✅ 数据库session导入成功")
        
        print("创建数据库session...")
        db = SessionLocal()
        print("✅ 数据库session创建成功")
        
        print("测试查询角色...")
        try:
            characters = character_crud.get_characters_by_novel(db, 1)
            print(f"✅ 查询成功，找到 {len(characters)} 个角色")
        except Exception as e:
            print(f"⚠️ 查询失败: {e}")
        
        db.close()
        print("✅ 测试完成")
        
    except Exception as e:
        print(f"❌ 导入失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_character_import() 