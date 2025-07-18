#!/usr/bin/env python3
"""
创建任务系统数据库表
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.db.session import engine
from app.db.models.task import Base as TaskBase
from app.models.novel import Base as NovelBase

def create_task_tables():
    """创建任务相关的数据库表"""
    print("创建任务系统数据库表...")
    
    try:
        # 创建任务相关表
        TaskBase.metadata.create_all(bind=engine)
        print("✅ 任务系统表创建成功")
        
        # 确保Novel表也存在（用于外键关联）
        NovelBase.metadata.create_all(bind=engine)
        print("✅ Novel表检查完成")
        
        print("🎉 数据库表创建完成！")
        
    except Exception as e:
        print(f"❌ 创建数据库表失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = create_task_tables()
    sys.exit(0 if success else 1)