#!/usr/bin/env python3
"""
测试章节摘要生成功能
"""
import sys
import asyncio
sys.path.append('.')

from app.db.session import SessionLocal
from app.services.novel_structure_service import NovelStructureService
from app.services.llm_service import LLMService
from app.db.models.novel import Novel

async def test_chapter_summary():
    print("=== 测试章节摘要生成功能 ===")
    
    db = SessionLocal()
    
    try:
        # 获取第一个小说
        novel = db.query(Novel).first()
        if not novel:
            print("没有找到小说，请先创建一个小说")
            return
        
        print(f"测试小说: {novel.title}")
        print(f"小说ID: {novel.id}")
        
        # 创建结构服务
        llm_service = LLMService()
        structure_service = NovelStructureService(llm_service)
        
        # 检查结构状态
        print("\n=== 检查小说结构状态 ===")
        structure_status = structure_service.check_novel_structure(db, novel.id)
        
        print(f"整体完成度: {structure_status['overall_completion']:.2%}")
        
        # 检查章节摘要任务
        chapter_summary_task = structure_status["tasks"].get("chapter_summaries")
        if chapter_summary_task:
            print(f"\n章节摘要任务状态:")
            print(f"- 完成: {chapter_summary_task['completed']}")
            print(f"- 详情: {chapter_summary_task['details']}")
            print(f"- 缺失字段: {chapter_summary_task['missing_fields']}")
        
        # 如果章节摘要任务未完成，尝试完成它
        if not chapter_summary_task["completed"]:
            print("\n=== 尝试完成章节摘要任务 ===")
            try:
                result = await structure_service.complete_missing_task(db, novel.id, "chapter_summaries")
                print(f"任务完成结果: {result}")
                
                # 重新检查状态
                print("\n=== 重新检查结构状态 ===")
                new_status = structure_service.check_novel_structure(db, novel.id)
                new_task = new_status["tasks"].get("chapter_summaries")
                if new_task:
                    print(f"更新后的章节摘要任务状态:")
                    print(f"- 完成: {new_task['completed']}")
                    print(f"- 详情: {new_task['details']}")
                
            except Exception as e:
                print(f"完成章节摘要任务失败: {e}")
                import traceback
                traceback.print_exc()
        
        # 显示章节摘要内容
        print("\n=== 章节摘要内容 ===")
        for volume in novel.volumes:
            print(f"卷: {volume.title}")
            for arc in volume.arcs:
                print(f"  情节段: {arc.title}")
                for chapter in arc.chapters:
                    print(f"    章节: {chapter.title}")
                    print(f"    摘要: {chapter.summary[:100]}..." if chapter.summary and len(chapter.summary) > 100 else f"    摘要: {chapter.summary}")
                    print()
        
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(test_chapter_summary()) 