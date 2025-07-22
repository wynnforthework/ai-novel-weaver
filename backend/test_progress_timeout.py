#!/usr/bin/env python3
"""
测试进度查询超时问题
"""
import requests
import json
import time

def test_progress_timeout():
    """测试进度查询超时问题"""
    print("=== 测试进度查询超时问题 ===")
    
    base_url = "http://localhost:8000"
    
    # 1. 启动一个生成任务
    print("\n1. 启动生成任务:")
    test_request = {
        "idea": "测试超时处理：一个程序员的修仙之路",
        "target_chapters": 3,
        "auto_create_content": True,
        "title": "超时测试小说"
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/v1/auto-novel/generate",
            headers={'Content-Type': 'application/json'},
            json=test_request,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            task_id = result.get('task_id')
            print(f"  ✅ 任务启动成功，ID: {task_id}")
        else:
            print(f"  ❌ 任务启动失败: {response.status_code}")
            return
            
    except Exception as e:
        print(f"  ❌ 启动任务异常: {e}")
        return
    
    # 2. 测试不同超时时间的进度查询
    print(f"\n2. 测试进度查询超时处理:")
    
    timeout_tests = [10, 20, 30, 45, 60]  # 不同的超时时间
    
    for timeout in timeout_tests:
        print(f"\n  测试 {timeout}秒 超时:")
        try:
            start_time = time.time()
            response = requests.get(
                f"{base_url}/api/v1/auto-novel/progress/{task_id}",
                timeout=timeout
            )
            end_time = time.time()
            
            if response.status_code == 200:
                progress = response.json()
                print(f"    ✅ 成功 ({end_time - start_time:.1f}s): {progress.get('stage')} - {progress.get('message')}")
                
                # 如果完成了就停止测试
                if progress.get('stage') in ['completed', 'failed']:
                    print(f"    任务已结束: {progress.get('stage')}")
                    break
            else:
                print(f"    ❌ HTTP错误: {response.status_code}")
                
        except requests.exceptions.Timeout:
            print(f"    ⏰ 超时: {timeout}秒")
        except Exception as e:
            print(f"    ❌ 异常: {e}")
        
        # 等待一段时间再测试下一个
        time.sleep(2)
    
    # 3. 测试连续查询的稳定性
    print(f"\n3. 测试连续查询稳定性:")
    
    success_count = 0
    timeout_count = 0
    error_count = 0
    
    for i in range(10):  # 连续查询10次
        try:
            start_time = time.time()
            response = requests.get(
                f"{base_url}/api/v1/auto-novel/progress/{task_id}",
                timeout=45  # 使用45秒超时
            )
            end_time = time.time()
            
            if response.status_code == 200:
                progress = response.json()
                success_count += 1
                print(f"    查询 {i+1}: ✅ ({end_time - start_time:.1f}s) {progress.get('stage')}")
                
                if progress.get('stage') in ['completed', 'failed']:
                    print(f"    任务已结束，停止测试")
                    break
            else:
                error_count += 1
                print(f"    查询 {i+1}: ❌ HTTP {response.status_code}")
                
        except requests.exceptions.Timeout:
            timeout_count += 1
            print(f"    查询 {i+1}: ⏰ 超时")
        except Exception as e:
            error_count += 1
            print(f"    查询 {i+1}: ❌ 异常: {e}")
        
        time.sleep(8)  # 8秒间隔，模拟前端查询
    
    print(f"\n  统计结果:")
    print(f"    成功: {success_count}")
    print(f"    超时: {timeout_count}")
    print(f"    错误: {error_count}")
    
    if timeout_count > 0:
        print(f"  ⚠️ 发现 {timeout_count} 次超时，建议增加前端超时时间")
    else:
        print(f"  ✅ 没有超时，当前设置合适")
    
    print("\n=== 测试完成 ===")

if __name__ == "__main__":
    test_progress_timeout()
