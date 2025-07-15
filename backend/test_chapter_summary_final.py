#!/usr/bin/env python3
"""
最终测试章节摘要修复
"""
import sys
import asyncio
sys.path.append('.')

from app.db.session import SessionLocal
from app.db.models.novel import Novel
from app.services.novel_structure_service import NovelStructureService
from app.services.llm_service import LLMService

async def test_chapter_summary_final():
    print("=== 最终测试章节摘要修复 ===")
    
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
        
        # 首先生成基本结构（如果没有的话）
        total_chapters = sum(len(arc.chapters) for volume in novel.volumes for arc in volume.arcs)
        print(f"当前章节数: {total_chapters}")
        
        if total_chapters == 0:
            print("\n=== 生成基本结构 ===")
            try:
                result = await structure_service.auto_generate_complete_structure(
                    db=db,
                    novel_id=novel.id,
                    target_word_count=30000,  # 3万字
                    chapters_per_arc=2,       # 每个情节段2章
                    force_regenerate=False
                )
                print(f"结构生成结果: {result}")
            except Exception as e:
                print(f"生成结构时出错: {e}")
                return
        
        # 重新获取小说
        novel = db.query(Novel).filter(Novel.id == 2).first()
        total_chapters = sum(len(arc.chapters) for volume in novel.volumes for arc in volume.arcs)
        print(f"生成后章节数: {total_chapters}")
        
        # 检查章节摘要任务
        print("\n=== 检查章节摘要任务 ===")
        structure_status = structure_service.check_novel_structure(db, novel.id)
        chapter_task = structure_status['tasks'].get('chapter_summaries')
        
        if chapter_task:
            print(f"章节摘要任务状态: {chapter_task['completed']}")
            print(f"任务详情: {chapter_task['details']}")
            
            # 如果任务未完成，尝试完成它
            if not chapter_task['completed']:
                print("\n=== 尝试完成章节摘要任务 ===")
                try:
                    result = await structure_service.complete_missing_task(db, novel.id, 'chapter_summaries')
                    
                    if result.get('success'):
                        print("✅ 章节摘要任务完成成功！")
                        print(f"完成结果: {result.get('result')}")
                    else:
                        print(f"❌ 章节摘要任务失败: {result.get('error')}")
                        
                except Exception as e:
                    print(f"❌ 执行章节摘要任务时出错: {e}")
                    print("错误详情:")
                    import traceback
                    traceback.print_exc()
            else:
                print("✅ 章节摘要任务已完成")
        
        # 最终检查所有章节的摘要
        print("\n=== 检查所有章节摘要 ===")
        novel = db.query(Novel).filter(Novel.id == 2).first()
        for volume in novel.volumes:
            for arc in volume.arcs:
                for chapter in arc.chapters:
                    summary_length = len(chapter.summary) if chapter.summary else 0
                    print(f"章节 {chapter.id}: {chapter.title} - 摘要长度: {summary_length}")
                    if summary_length > 0:
                        print(f"  摘要: {chapter.summary[:100]}{'...' if summary_length > 100 else ''}")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(test_chapter_summary_final()) 