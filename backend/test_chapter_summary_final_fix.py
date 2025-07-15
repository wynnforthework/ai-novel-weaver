#!/usr/bin/env python3
"""
最终测试章节摘要任务修复
"""
import sys
import asyncio
import requests
sys.path.append('.')

from app.db.session import SessionLocal
from app.db.models.novel import Novel

async def test_chapter_summary_final_fix():
    print("=== 最终测试章节摘要任务修复 ===")
    
    # 1. 首先通过API检查结构状态
    print("\n1. 检查结构状态:")
    try:
        response = requests.get('http://localhost:8000/api/v1/structure/novels/2/status')
        if response.status_code == 200:
            data = response.json()
            chapter_task = data['tasks'].get('chapter_summaries')
            if chapter_task:
                print(f"章节摘要任务状态: {chapter_task['completed']}")
                print(f"任务详情: {chapter_task['details']}")
            else:
                print("未找到章节摘要任务")
        else:
            print(f"获取结构状态失败: {response.status_code}")
    except Exception as e:
        print(f"API请求失败: {e}")
    
    # 2. 如果需要，先生成结构
    db = SessionLocal()
    try:
        novel = db.query(Novel).filter(Novel.id == 2).first()
        if novel:
            total_chapters = sum(len(arc.chapters) for volume in novel.volumes for arc in volume.arcs)
            print(f"\n2. 当前章节数: {total_chapters}")
            
            if total_chapters == 0:
                print("没有章节，需要先生成结构...")
                # 这里可以调用自动生成结构的API
                print("请先通过前端或API生成小说结构")
                return
    except Exception as e:
        print(f"检查章节数时出错: {e}")
    finally:
        db.close()
    
    # 3. 尝试完成章节摘要任务
    print("\n3. 尝试完成章节摘要任务:")
    try:
        complete_response = requests.post(
            'http://localhost:8000/api/v1/structure/novels/2/complete-task',
            json={'task_id': 'chapter_summaries'},
            headers={'Content-Type': 'application/json'}
        )
        
        print(f"API响应状态码: {complete_response.status_code}")
        
        if complete_response.status_code == 200:
            print("✅ 章节摘要任务完成成功！")
            result = complete_response.json()
            print(f"结果: {result}")
        else:
            print("❌ 章节摘要任务失败")
            try:
                error_data = complete_response.json()
                print(f"错误详情: {error_data}")
            except:
                print(f"无法解析错误响应: {complete_response.text}")
    except Exception as e:
        print(f"API调用时出错: {e}")
    
    # 4. 再次检查结构状态
    print("\n4. 再次检查结构状态:")
    try:
        response = requests.get('http://localhost:8000/api/v1/structure/novels/2/status')
        if response.status_code == 200:
            data = response.json()
            chapter_task = data['tasks'].get('chapter_summaries')
            if chapter_task:
                print(f"最终章节摘要任务状态: {chapter_task['completed']}")
                print(f"最终任务详情: {chapter_task['details']}")
            print(f"整体完成度: {data.get('overall_completion', 0):.2%}")
        else:
            print(f"获取结构状态失败: {response.status_code}")
    except Exception as e:
        print(f"API请求失败: {e}")

if __name__ == "__main__":
    asyncio.run(test_chapter_summary_final_fix()) 