#!/usr/bin/env python3
"""
测试完成任务API端点
"""
import sys
import asyncio
import requests
import json
sys.path.append('.')

from app.db.session import SessionLocal
from app.db.models.novel import Novel
from app.services.novel_structure_service import NovelStructureService
from app.services.llm_service import LLMService

async def test_complete_task_api():
    print("=== 测试完成任务API端点 ===")
    
    # 首先测试直接调用服务
    print("\n1. 测试直接调用服务:")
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
        
        # 检查结构状态
        structure_status = structure_service.check_novel_structure(db, novel.id)
        chapter_task = structure_status['tasks'].get('chapter_summaries')
        
        if chapter_task:
            print(f"章节摘要任务状态: {chapter_task['completed']}")
            print(f"任务详情: {chapter_task['details']}")
            
            if not chapter_task['completed']:
                print("\n尝试直接调用complete_missing_task:")
                try:
                    result = await structure_service.complete_missing_task(db, novel.id, 'chapter_summaries')
                    print(f"✅ 服务调用成功: {result}")
                except Exception as e:
                    print(f"❌ 服务调用失败: {e}")
                    import traceback
                    traceback.print_exc()
        
    except Exception as e:
        print(f"直接调用服务时出错: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()
    
    # 然后测试API端点
    print("\n2. 测试API端点:")
    try:
        # 首先检查结构状态
        response = requests.get('http://localhost:8000/api/v1/structure/novels/2/status')
        if response.status_code == 200:
            data = response.json()
            chapter_task = data['tasks'].get('chapter_summaries')
            if chapter_task:
                print(f"API - 章节摘要任务状态: {chapter_task['completed']}")
                print(f"API - 任务详情: {chapter_task['details']}")
                
                if not chapter_task['completed']:
                    print("\n尝试调用完成任务API:")
                    
                    # 调用完成任务API
                    complete_response = requests.post(
                        'http://localhost:8000/api/v1/structure/novels/2/complete-task',
                        json={'task_id': 'chapter_summaries'},
                        headers={'Content-Type': 'application/json'}
                    )
                    
                    print(f"API响应状态码: {complete_response.status_code}")
                    print(f"API响应内容: {complete_response.text}")
                    
                    if complete_response.status_code == 200:
                        print("✅ API调用成功")
                        result = complete_response.json()
                        print(f"结果: {result}")
                    else:
                        print("❌ API调用失败")
                        try:
                            error_data = complete_response.json()
                            print(f"错误详情: {error_data}")
                        except:
                            print(f"无法解析错误响应: {complete_response.text}")
        else:
            print(f"获取结构状态失败: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"API调用时出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_complete_task_api()) 