#!/usr/bin/env python3
"""
测试章节摘要修复
"""
import sys
import asyncio
sys.path.append('.')

from app.db.session import SessionLocal
from app.db.models.novel import Novel
from app.services.novel_structure_service import NovelStructureService
from app.services.llm_service import LLMService

async def test_chapter_summary_fix():
    print("=== 测试章节摘要修复 ===")
    
    db = SessionLocal()
    
    try:
        # 获取小说
        novel = db.query(Novel).filter(Novel.id == 2).first()
        if not novel:
            print("小说不存在")
            return
        
        print(f"小说: {novel.title}")
        
        # 创建结构服务
        llm_service = LLMService()
        structure_service = NovelStructureService(llm_service)
        
        # 首先检查当前结构
        print("\n=== 检查当前结构 ===")
        structure_status = structure_service.check_novel_structure(db, novel.id)
        print(f"完成度: {structure_status['overall_completion']:.2%}")
        
        # 检查章节摘要任务
        chapter_task = structure_status['tasks'].get('chapter_summaries')
        if chapter_task:
            print(f"章节摘要任务: {chapter_task['completed']} - {chapter_task['details']}")
        
        # 如果没有章节，先生成结构
        total_chapters = sum(len(arc.chapters) for volume in novel.volumes for arc in volume.arcs)
        print(f"当前章节数: {total_chapters}")
        
        if total_chapters == 0:
            print("\n=== 生成基本结构 ===")
            result = await structure_service.auto_generate_complete_structure(
                db=db,
                novel_id=novel.id,
                target_word_count=50000,  # 5万字
                chapters_per_arc=3,       # 每个情节段3章
                force_regenerate=False
            )
            print(f"结构生成结果: {result}")
        
        # 重新获取小说并检查
        novel = db.query(Novel).filter(Novel.id == 2).first()
        total_chapters = sum(len(arc.chapters) for volume in novel.volumes for arc in volume.arcs)
        print(f"\n生成后章节数: {total_chapters}")
        
        # 再次检查结构状态
        structure_status = structure_service.check_novel_structure(db, novel.id)
        print(f"完成度: {structure_status['overall_completion']:.2%}")
        
        # 检查章节摘要任务
        chapter_task = structure_status['tasks'].get('chapter_summaries')
        if chapter_task:
            print(f"章节摘要任务: {chapter_task['completed']} - {chapter_task['details']}")
        
        # 如果章节摘要任务未完成，尝试完成它
        if chapter_task and not chapter_task['completed']:
            print("\n=== 完成章节摘要任务 ===")
            result = await structure_service.complete_missing_task(db, novel.id, 'chapter_summaries')
            print(f"章节摘要任务完成结果: {result}")
        
        # 最终检查
        structure_status = structure_service.check_novel_structure(db, novel.id)
        chapter_task = structure_status['tasks'].get('chapter_summaries')
        if chapter_task:
            print(f"\n最终章节摘要任务状态: {chapter_task['completed']} - {chapter_task['details']}")
        
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(test_chapter_summary_fix()) 