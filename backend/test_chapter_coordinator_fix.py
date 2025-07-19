#!/usr/bin/env python3
"""
测试章节协调器修复
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.db.session import SessionLocal
from app.crud import novel as novel_crud, arc as arc_crud
from app.services.llm_service import LLMService
from app.core.orchestrator.agent_coordinator import AgentCoordinator
from app.db.models.novel import Chapter as ChapterORM

def test_chapter_coordinator():
    """测试章节协调器是否能正确处理章节对象"""
    
    print("=== 测试章节协调器修复 ===")
    
    try:
        # 创建数据库会话
        db = SessionLocal()
        
        # 获取一个小说
        novel = novel_crud.get_novel(db, novel_id=1)
        if not novel:
            print("❌ 没有找到小说，请先创建小说")
            return
        
        print(f"✅ 找到小说: {novel.title}")
        
        # 获取一个弧线
        if not novel.volumes:
            print("❌ 小说没有卷")
            return
        
        volume = novel.volumes[0]
        if not volume.arcs:
            print("❌ 卷没有弧线")
            return
        
        arc = volume.arcs[0]
        print(f"✅ 找到弧线: {arc.title}")
        
        # 创建一个测试章节
        test_chapter = ChapterORM(
            title="测试章节",
            summary="这是一个测试章节",
            content="",
            arc_id=arc.id
        )
        
        print(f"✅ 创建测试章节: {test_chapter.title}")
        
        # 创建LLM服务
        llm_service = LLMService()
        
        # 创建协调器
        coordinator = AgentCoordinator(llm_service, novel.id)
        
        print("✅ 创建协调器成功")
        
        # 测试创建章节（只创建大纲，不创建内容）
        print("🔄 测试创建章节大纲...")
        result = coordinator.create_chapter_with_coordinator(test_chapter, auto_create_content=False)
        
        print(f"✅ 协调器结果: {result}")
        
        if result.get("status") == "success":
            print("🎉 测试成功！章节协调器修复有效")
        else:
            print(f"⚠️ 测试部分成功，但有警告: {result.get('message')}")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        if 'db' in locals():
            db.close()

if __name__ == "__main__":
    test_chapter_coordinator()
    print("\n✅ 测试完成！") 