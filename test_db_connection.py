#!/usr/bin/env python3
"""
数据库连接测试脚本
"""

import sys
import os

# 添加backend目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

try:
    from backend.app.db.session import SessionLocal, engine
    from backend.app.crud import novel as novel_crud
    
    print("正在测试数据库连接...")
    
    # 测试数据库连接
    db = SessionLocal()
    try:
        # 尝试获取小说列表
        novels = novel_crud.get_novels(db, skip=0, limit=10)
        print(f"数据库连接成功！找到 {len(novels)} 部小说")
        
        for novel in novels:
            print(f"- {novel.title}: {novel.high_level_concept[:50]}...")
            
    except Exception as e:
        print(f"数据库查询失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()
        
except ImportError as e:
    print(f"导入模块失败: {e}")
    import traceback
    traceback.print_exc()
except Exception as e:
    print(f"其他错误: {e}")
    import traceback
    traceback.print_exc()