#!/usr/bin/env python3
"""
简单测试章节摘要任务
"""
import sys
import asyncio
sys.path.append('.')

from app.db.session import SessionLocal
from app.db.models.novel import Novel
from app.services.novel_structure_service import NovelStructureService
from app.services.llm_service import LLMService

async def simple_test():
    print("=== 简单测试章节摘要任务 ===")
    
    db = SessionLocal()
    
    try:
        # 获取小说
        novel = db.query(Novel).filter(Novel.id == 2).first()
        if not novel:
            print("小说不存在")
            return
        
        print(f"小说: {novel.title}")
        print(f"卷数: {len(novel.volumes)}")
        
        # 检查是否有章节
        total_chapters = 0
        for volume in novel.volumes:
            print(f"  卷: {volume.title}")
            for arc in volume.arcs:
                print(f"    情节段: {arc.title}")
                print(f"    章节数: {len(arc.chapters)}")
                total_chapters += len(arc.chapters)
        
        print(f"总章节数: {total_chapters}")
        
        if total_chapters == 0:
            print("没有章节，先生成结构...")
            llm_service = LLMService()
            structure_service = NovelStructureService(llm_service)
            
            result = await structure_service.auto_generate_complete_structure(
                db=db,
                novel_id=novel.id,
                target_word_count=20000,
                chapters_per_arc=2,
                force_regenerate=False
            )
            
            print(f"结构生成结果: {result}")
            
            # 重新获取小说
            novel = db.query(Novel).filter(Novel.id == 2).first()
            total_chapters = sum(len(arc.chapters) for volume in novel.volumes for arc in volume.arcs)
            print(f"生成后总章节数: {total_chapters}")
        
        # 现在尝试完成章节摘要任务
        if total_chapters > 0:
            print("\n=== 尝试完成章节摘要任务 ===")
            llm_service = LLMService()
            structure_service = NovelStructureService(llm_service)
            
            try:
                result = await structure_service.complete_missing_task(db, novel.id, 'chapter_summaries')
                print(f"✅ 章节摘要任务完成: {result}")
            except Exception as e:
                print(f"❌ 章节摘要任务失败: {e}")
                print("详细错误:")
                import traceback
                traceback.print_exc()
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(simple_test()) 