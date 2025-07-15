#!/usr/bin/env python3
"""
调试小说结构
"""
import sys
import asyncio
sys.path.append('.')

from app.db.session import SessionLocal
from app.db.models.novel import Novel
from app.services.novel_structure_service import NovelStructureService
from app.services.llm_service import LLMService

async def debug_novel_structure():
    print("=== 调试小说结构 ===")
    
    db = SessionLocal()
    
    try:
        # 获取小说
        novel = db.query(Novel).filter(Novel.id == 2).first()
        if not novel:
            print("小说不存在")
            return
        
        print(f"小说: {novel.title}")
        print(f"核心概念: {novel.high_level_concept}")
        
        # 检查小说结构
        print(f"\n=== 小说结构 ===")
        print(f"卷数: {len(novel.volumes)}")
        
        total_chapters = 0
        for i, volume in enumerate(novel.volumes):
            print(f"  卷{i+1}: {volume.title}")
            print(f"    情节段数: {len(volume.arcs)}")
            
            for j, arc in enumerate(volume.arcs):
                print(f"    情节段{j+1}: {arc.title}")
                print(f"      章节数: {len(arc.chapters)}")
                
                for k, chapter in enumerate(arc.chapters):
                    total_chapters += 1
                    summary_length = len(chapter.summary) if chapter.summary else 0
                    print(f"        章节{k+1}: {chapter.title}")
                    print(f"          摘要长度: {summary_length}")
                    print(f"          摘要: {chapter.summary[:100]}{'...' if summary_length > 100 else ''}")
        
        print(f"\n总章节数: {total_chapters}")
        
        # 使用结构服务检查
        print(f"\n=== 使用结构服务检查 ===")
        llm_service = LLMService()
        structure_service = NovelStructureService(llm_service)
        
        # 检查章节摘要任务
        chapter_summary_task = None
        for task in structure_service.structure_tasks:
            if task.task_id == "chapter_summaries":
                chapter_summary_task = task
                break
        
        if chapter_summary_task:
            print(f"章节摘要任务: {chapter_summary_task.name}")
            task_status = structure_service._check_task_completion(novel, chapter_summary_task)
            print(f"任务完成状态: {task_status}")
        
        # 检查整体结构状态
        structure_status = structure_service.check_novel_structure(db, novel.id)
        print(f"\n=== 整体结构状态 ===")
        print(f"完成度: {structure_status['overall_completion']:.2%}")
        for task_id, task_info in structure_status['tasks'].items():
            print(f"任务 {task_id}: {task_info['completed']} - {task_info['details']}")
        
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(debug_novel_structure()) 