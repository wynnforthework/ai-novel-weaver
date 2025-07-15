#!/usr/bin/env python3
"""
检查小说结构
"""
import sys
sys.path.append('.')

from app.db.session import SessionLocal
from app.db.models.novel import Novel

def check_novel_structure():
    db = SessionLocal()
    
    try:
        # 获取小说ID为2的小说
        novel = db.query(Novel).filter(Novel.id == 2).first()
        if not novel:
            print("小说不存在")
            return
        
        print(f"小说: {novel.title}")
        print(f"卷数: {len(novel.volumes)}")
        
        total_chapters = 0
        chapters_with_summary = 0
        chapters_without_summary = 0
        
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
                    
                    if summary_length > 50:  # 认为长度大于50的摘要是有效的
                        chapters_with_summary += 1
                    else:
                        chapters_without_summary += 1
                        print(f"          摘要内容: '{chapter.summary}'")
        
        print(f"\n=== 统计 ===")
        print(f"总章节数: {total_chapters}")
        print(f"有有效摘要的章节: {chapters_with_summary}")
        print(f"需要生成摘要的章节: {chapters_without_summary}")
        
    except Exception as e:
        print(f"错误: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    check_novel_structure() 