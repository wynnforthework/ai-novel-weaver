#!/usr/bin/env python3
"""
测试进度查询API的稳定性
"""
import sys
import os
import requests
import time
import json

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_progress_api():
    """测试进度查询API"""
    print("=== 测试进度查询API稳定性 ===")
    
    base_url = "http://localhost:8000/api/v1/auto-novel"
    
    # 1. 测试不存在的任务ID
    print("\n1. 测试不存在的任务ID:")
    test_task_id = "test-task-12345"
    
    try:
        response = requests.get(f"{base_url}/progress/{test_task_id}", timeout=10)
        print(f"  状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"  响应数据: {json.dumps(data, indent=2, ensure_ascii=False)}")
            
            if data.get("stage") == "not_found":
                print(f"  ✅ 正确处理不存在的任务")
            else:
                print(f"  ❌ 未正确处理不存在的任务")
        else:
            print(f"  ❌ 意外的状态码: {response.status_code}")
            
    except requests.exceptions.Timeout:
        print(f"  ❌ 请求超时")
    except requests.exceptions.ConnectionError:
        print(f"  ❌ 连接错误")
    except Exception as e:
        print(f"  ❌ 其他错误: {e}")
    
    # 2. 测试多次快速请求
    print("\n2. 测试多次快速请求:")
    success_count = 0
    total_requests = 10
    
    for i in range(total_requests):
        try:
            start_time = time.time()
            response = requests.get(f"{base_url}/progress/{test_task_id}", timeout=5)
            end_time = time.time()
            
            if response.status_code == 200:
                success_count += 1
                print(f"  请求 {i+1}: ✅ 成功 ({end_time - start_time:.2f}s)")
            else:
                print(f"  请求 {i+1}: ❌ 失败 (状态码: {response.status_code})")
                
        except Exception as e:
            print(f"  请求 {i+1}: ❌ 异常 ({e})")
        
        time.sleep(0.1)  # 短暂间隔
    
    print(f"  成功率: {success_count}/{total_requests} ({success_count/total_requests*100:.1f}%)")
    
    # 3. 测试长时间连接
    print("\n3. 测试长时间连接:")
    try:
        start_time = time.time()
        response = requests.get(f"{base_url}/progress/{test_task_id}", timeout=15)
        end_time = time.time()
        
        print(f"  连接时间: {end_time - start_time:.2f}s")
        print(f"  状态码: {response.status_code}")
        
        if response.status_code == 200:
            print(f"  ✅ 长时间连接成功")
        else:
            print(f"  ❌ 长时间连接失败")
            
    except requests.exceptions.Timeout:
        print(f"  ❌ 长时间连接超时")
    except Exception as e:
        print(f"  ❌ 长时间连接异常: {e}")
    
    # 4. 测试并发请求
    print("\n4. 测试并发请求:")
    import threading
    import queue
    
    results = queue.Queue()
    
    def make_request(request_id):
        try:
            response = requests.get(f"{base_url}/progress/{test_task_id}", timeout=10)
            results.put(("success", request_id, response.status_code))
        except Exception as e:
            results.put(("error", request_id, str(e)))
    
    # 启动5个并发请求
    threads = []
    for i in range(5):
        thread = threading.Thread(target=make_request, args=(i,))
        threads.append(thread)
        thread.start()
    
    # 等待所有线程完成
    for thread in threads:
        thread.join()
    
    # 收集结果
    success_count = 0
    while not results.empty():
        result_type, request_id, result = results.get()
        if result_type == "success":
            success_count += 1
            print(f"  并发请求 {request_id}: ✅ 成功 (状态码: {result})")
        else:
            print(f"  并发请求 {request_id}: ❌ 失败 ({result})")
    
    print(f"  并发成功率: {success_count}/5 ({success_count/5*100:.1f}%)")
    
    print("\n=== 测试完成 ===")
    print("如果所有测试都通过，说明进度查询API已经修复")

if __name__ == "__main__":
    test_progress_api()
