#!/usr/bin/env python3
"""
测试时间轴功能的修复
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import requests
import json
import time
from datetime import datetime

def test_auto_novel_timeline():
    """测试一键写小说的时间轴功能"""
    
    # 启动一个小说生成任务
    print("🚀 开始测试一键写小说时间轴功能...")
    
    # 1. 发起生成请求
    generate_url = "http://localhost:8000/api/v1/auto-novel/generate"
    generate_payload = {
        "idea": "测试时间轴功能：一个程序员学习写小说的故事",
        "target_chapters": 3,  # 测试用，只生成3章
        "auto_create_content": True
    }
    
    try:
        response = requests.post(generate_url, json=generate_payload)
        print(f"生成请求响应: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"生成任务已启动: {result.get('message', 'Unknown')}")
            
            # 提取任务ID
            task_id_match = None
            if 'message' in result:
                import re
                task_id_match = re.search(r'任务ID: ([a-f0-9-]+)', result['message'])
            
            if task_id_match:
                task_id = task_id_match.group(1)
                print(f"任务ID: {task_id}")
                
                # 2. 轮询进度
                progress_url = f"http://localhost:8000/api/v1/auto-novel/progress/{task_id}"
                
                print("\n📊 开始监控进度...")
                chapter_completions = []
                
                while True:
                    try:
                        progress_response = requests.get(progress_url)
                        if progress_response.status_code == 200:
                            progress_data = progress_response.json()
                            
                            print(f"\n[{datetime.now().strftime('%H:%M:%S')}] 步骤 {progress_data.get('step', 0)}: {progress_data.get('message', '')}")
                            
                            # 检查统计信息
                            if 'stats' in progress_data:
                                stats = progress_data['stats']
                                print(f"  📈 章节进度: {stats.get('current_chapter', 0)}/{stats.get('total_chapters', 0)}")
                                print(f"  ⏱️  总耗时: {stats.get('total_elapsed_time', 0):.1f}s")
                                
                                if 'chapter_completion_times' in stats:
                                    completions = stats['chapter_completion_times']
                                    print(f"  📚 章节完成时间: {len(completions)} 个")
                                    
                                    for completion in completions:
                                        print(f"    - 第{completion['chapter_number']}章: {completion['completion_time']:.1f}s")
                                        
                                        # 检查新完成的章节
                                        if completion not in chapter_completions:
                                            chapter_completions.append(completion)
                                            print(f"  🎉 新章节完成: 第{completion['chapter_number']}章 在 {completion['completion_time']:.1f}s")
                            
                            # 检查是否完成
                            if progress_data.get('completed', False):
                                print(f"\n✅ 生成完成!")
                                
                                if 'result' in progress_data:
                                    result = progress_data['result']
                                    if result.get('success', False):
                                        print(f"  📖 小说标题: {result.get('novel_title', 'Unknown')}")
                                        print(f"  📄 总章节数: {result.get('total_chapters', 0)}")
                                        
                                        if 'chapter_stats' in result:
                                            stats = result['chapter_stats']
                                            print(f"  ⏱️  总耗时: {stats.get('total_time', 0):.1f}s")
                                            print(f"  📊 平均每章: {stats.get('average_time_per_chapter', 0):.1f}s")
                                            
                                            if 'chapter_completion_times' in stats:
                                                completions = stats['chapter_completion_times']
                                                print(f"  🎯 最终章节完成时间:")
                                                for completion in completions:
                                                    print(f"    - 第{completion['chapter_number']}章: {completion['completion_time']:.1f}s")
                                    else:
                                        print(f"  ❌ 生成失败: {result.get('error', 'Unknown error')}")
                                
                                break
                            
                            # 等待2秒后继续轮询
                            time.sleep(2)
                        else:
                            print(f"获取进度失败: {progress_response.status_code}")
                            break
                            
                    except Exception as e:
                        print(f"轮询进度错误: {e}")
                        break
                        
                print(f"\n🎯 测试完成! 总共记录了 {len(chapter_completions)} 个章节完成时间点")
                
            else:
                print("❌ 无法提取任务ID")
                
        else:
            print(f"❌ 生成请求失败: {response.status_code}")
            try:
                error_data = response.json()
                print(f"错误信息: {error_data}")
            except:
                print(f"响应内容: {response.text}")
                
    except Exception as e:
        print(f"❌ 测试失败: {e}")

if __name__ == "__main__":
    test_auto_novel_timeline() 