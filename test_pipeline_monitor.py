#!/usr/bin/env python3
"""
测试流水线监控系统
"""

import requests
import json
import time

def test_pipeline_monitor():
    """测试流水线监控系统"""
    
    base_url = "http://localhost:8000"
    novel_id = 1  # 假设小说ID为1
    
    print("🧪 测试流水线监控系统")
    print("=" * 50)
    
    # 1. 测试更新流水线执行数据
    print("1. 测试更新流水线执行数据...")
    
    test_execution_data = {
        "blueprint_StoryBlueprintAgent": {
            "stage": "blueprint",
            "agent": "StoryBlueprintAgent",
            "inputs": {
                "concept": "一个关于时间旅行的科幻故事"
            },
            "result": {
                "title": "时间旅行者的日记",
                "genre": "科幻",
                "setting": "现代都市",
                "main_character": "李小明",
                "plot_outline": "主角发现了一本神秘的日记，能够预测未来..."
            },
            "executed_at": "2024-01-01T10:00:00",
            "success": True
        },
        "arc_outline_ArcOutlineAgent": {
            "stage": "arc_outline",
            "agent": "ArcOutlineAgent",
            "inputs": {
                "blueprint": "时间旅行者的日记故事蓝图",
                "memory_context": "{}"
            },
            "result": {
                "volume_1": {
                    "title": "发现日记",
                    "arcs": [
                        {
                            "title": "神秘日记",
                            "summary": "主角发现了一本能够预测未来的日记"
                        }
                    ]
                }
            },
            "executed_at": "2024-01-01T10:05:00",
            "success": True
        },
        "chapter_summary_SummaryAgent": {
            "stage": "chapter_summary",
            "agent": "SummaryAgent",
            "inputs": {
                "arc_outline": "神秘日记弧线大纲",
                "memory_context": "{}"
            },
            "result": {
                "title": "第1章 神秘日记",
                "summary": "李小明在图书馆发现了一本古老的日记，翻开后发现里面记录的都是未来发生的事情..."
            },
            "executed_at": "2024-01-01T10:10:00",
            "success": True
        },
        "chapter_content_ContentAgent": {
            "stage": "chapter_content",
            "agent": "ContentAgent",
            "inputs": {
                "chapter_summary": "第1章 神秘日记的摘要",
                "memory_context": "{}",
                "language": "Chinese",
                "word_count_min": 1000,
                "word_count_max": 3000,
                "existing_title": "第1章 神秘日记"
            },
            "result": {
                "title": "第1章 神秘日记",
                "summary": "李小明在图书馆发现了一本古老的日记...",
                "content": "夜幕降临，图书馆里只剩下李小明一个人。他正在为明天的考试做准备，突然在书架的最深处发现了一本看起来非常古老的日记..."
            },
            "executed_at": "2024-01-01T10:15:00",
            "success": True
        }
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/v1/novels/{novel_id}/pipeline/update-execution-data",
            json=test_execution_data,
            timeout=10
        )
        
        if response.status_code == 200:
            print("✅ 流水线执行数据更新成功")
        else:
            print(f"❌ 流水线执行数据更新失败: {response.status_code}")
            print(response.text)
            return False
            
    except Exception as e:
        print(f"❌ 更新流水线执行数据时出错: {e}")
        return False
    
    # 2. 测试获取流水线执行数据
    print("\n2. 测试获取流水线执行数据...")
    
    try:
        response = requests.get(
            f"{base_url}/api/v1/novels/{novel_id}/pipeline/execution-data",
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ 流水线执行数据获取成功")
            print(f"   小说ID: {data['novel_id']}")
            print(f"   执行步骤数: {len(data['execution_data'])}")
            print(f"   最后更新: {data['last_updated']}")
            
            # 显示执行步骤详情
            print("\n   执行步骤详情:")
            for step_key, step_data in data['execution_data'].items():
                print(f"   - {step_data['agent']} ({step_data['stage']})")
                print(f"     状态: {'✅ 成功' if step_data['success'] else '❌ 失败'}")
                print(f"     时间: {step_data['executed_at']}")
                
        else:
            print(f"❌ 获取流水线执行数据失败: {response.status_code}")
            print(response.text)
            return False
            
    except Exception as e:
        print(f"❌ 获取流水线执行数据时出错: {e}")
        return False
    
    # 3. 测试获取流水线状态
    print("\n3. 测试获取流水线状态...")
    
    try:
        response = requests.get(
            f"{base_url}/api/v1/novels/{novel_id}/pipeline/status",
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ 流水线状态获取成功")
            print(f"   状态: {data['status']}")
            print(f"   当前阶段: {data['current_stage']}")
            print(f"   进度: {data['progress']:.1%}")
            print(f"   已完成阶段: {len(data['stages_completed'])}")
            print(f"   剩余阶段: {len(data['stages_remaining'])}")
            
        else:
            print(f"❌ 获取流水线状态失败: {response.status_code}")
            print(response.text)
            return False
            
    except Exception as e:
        print(f"❌ 获取流水线状态时出错: {e}")
        return False
    
    print("\n🎉 流水线监控系统测试完成！")
    print("\n📝 使用说明:")
    print("1. 在创作台中切换到'流水线监控'阶段")
    print("2. 查看所有智能体的执行结果")
    print("3. 点击步骤可以展开查看详细信息")
    print("4. 数据会每30秒自动刷新")
    
    return True

if __name__ == "__main__":
    test_pipeline_monitor() 