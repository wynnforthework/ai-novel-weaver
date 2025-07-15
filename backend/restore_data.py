#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__)))

from app.db.session import SessionLocal, engine, Base
from app.db.models.novel import Novel, Volume, Arc, Chapter
from app.db.models.inspiration import Inspiration
import json

def restore_database():
    """恢复数据库并创建测试数据"""
    print("正在恢复数据库...")
    
    # 重新创建所有表
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # 创建测试小说
        novel = Novel(
            title="测试小说：异界修仙传",
            high_level_concept="一个现代程序员穿越到修仙世界，利用编程思维修炼成仙的故事",
            config={
                "language": "Chinese",
                "word_count_min": 300,
                "word_count_max": 1000,
                "main_plot": "主角林风穿越到修仙世界，发现修炼可以用编程思维来理解和优化",
                "key_characters": [
                    {
                        "name": "林风",
                        "role": "主角",
                        "characteristics": "聪明、理性、善于思考"
                    },
                    {
                        "name": "青云子",
                        "role": "师父",
                        "characteristics": "仙风道骨、博学多识"
                    }
                ],
                "world_setting": "修仙世界，有各种门派和修炼体系",
                "themes": ["成长", "智慧", "友情"]
            }
        )
        db.add(novel)
        db.flush()  # 获取novel.id
        
        # 创建第一卷
        volume1 = Volume(
            title="第一卷：初入修仙界",
            summary="主角穿越到修仙世界，开始了解这个世界的规则",
            blueprint=json.dumps({
                "core_conflict": "主角需要适应新世界并开始修炼",
                "key_characters": ["林风", "青云子"],
                "emotional_arc": "从困惑到适应到初步成长",
                "climax_events": ["拜师", "第一次修炼成功"]
            }, ensure_ascii=False),
            novel_id=novel.id
        )
        db.add(volume1)
        db.flush()
        
        # 创建第一个情节段
        arc1 = Arc(
            title="穿越与适应",
            summary=json.dumps({
                "theme": "适应新环境",
                "starting_state": "主角刚刚穿越，对新世界一无所知",
                "ending_state": "主角基本了解了修仙世界的规则",
                "chapters": ["穿越异界", "初遇修仙者", "拜师学艺"]
            }, ensure_ascii=False),
            volume_id=volume1.id
        )
        db.add(arc1)
        db.flush()
        
        # 创建几个章节
        chapters = [
            {
                "title": "第一章：穿越异界",
                "summary": "程序员林风在加班时突然穿越到一个陌生的世界",
                "content": "深夜的办公室里，林风正在调试一个复杂的算法。突然，屏幕上出现了奇怪的符号，一阵眩晕后，他发现自己来到了一个完全陌生的世界..."
            },
            {
                "title": "第二章：初遇修仙者",
                "summary": "林风遇到了第一个修仙者，了解到这个世界的基本规则",
                "content": "林风小心翼翼地在森林中前行，突然听到了激烈的打斗声。他躲在树后偷看，只见一个白衣老者正在与一只巨大的妖兽战斗..."
            },
            {
                "title": "第三章：拜师学艺",
                "summary": "林风拜青云子为师，开始学习修仙的基础知识",
                "content": "青云子看着眼前这个奇怪的年轻人，虽然没有修炼基础，但思维敏捷，决定收他为徒。'修仙之道，在于感悟天地之理...'青云子开始传授基础心法。"
            }
        ]
        
        for chapter_data in chapters:
            chapter = Chapter(
                title=chapter_data["title"],
                summary=chapter_data["summary"],
                content=chapter_data["content"],
                arc_id=arc1.id
            )
            db.add(chapter)
        
        # 创建一些灵感
        inspirations = [
            {
                "idea": "修仙世界中的编程思维",
                "blueprint": "主角用编程的逻辑思维来理解修仙法则，比如把功法当作代码来优化"
            },
            {
                "idea": "现代知识在古代世界的应用",
                "blueprint": "主角利用现代的科学知识来解释和改进修仙技术"
            }
        ]
        
        for insp_data in inspirations:
            inspiration = Inspiration(
                idea=insp_data["idea"],
                blueprint=insp_data["blueprint"]
            )
            db.add(inspiration)
        
        db.commit()
        print("数据库恢复完成！")
        print(f"创建了小说：{novel.title}")
        print(f"创建了 {len(chapters)} 个章节")
        print(f"创建了 {len(inspirations)} 个灵感")
        
    except Exception as e:
        print(f"恢复数据库时出错: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    restore_database() 