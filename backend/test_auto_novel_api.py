#!/usr/bin/env python3
"""
测试一键成书API
"""
import requests
import json
import time

def test_auto_novel_api():
    """测试一键成书API"""
    print("=== 测试一键成书API ===")
    
    base_url = "http://localhost:8000"
    
    # 1. 测试后端服务是否运行
    print("\n1. 测试后端服务连接:")
    try:
        response = requests.get(f"{base_url}/docs", timeout=5)
        if response.status_code == 200:
            print("  ✅ 后端服务正常运行")
        else:
            print(f"  ⚠️ 后端服务响应异常: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("  ❌ 无法连接到后端服务，请确保后端正在运行")
        print("  提示: 运行 'cd backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000'")
        return
    except Exception as e:
        print(f"  ❌ 连接测试失败: {e}")
        return
    
    # 2. 测试LLM设置
    print("\n2. 测试LLM设置:")
    try:
        response = requests.get(f"{base_url}/api/v1/settings/llm-settings", timeout=10)
        if response.status_code == 200:
            settings = response.json()
            print(f"  ✅ LLM设置正常")
            print(f"  模式: {settings.get('mode')}")
            print(f"  提供商: {settings.get('selectedProvider')}")
            print(f"  模型: {settings.get('defaultModel')}")
            
            # 检查moonshot配置
            moonshot_config = settings.get('providers', {}).get('moonshot', {})
            if moonshot_config.get('apiKey'):
                print(f"  ✅ Moonshot API密钥已配置")
            else:
                print(f"  ❌ Moonshot API密钥未配置")
        else:
            print(f"  ❌ LLM设置获取失败: {response.status_code}")
            print(f"  响应: {response.text}")
    except Exception as e:
        print(f"  ❌ LLM设置测试失败: {e}")
    
    # 3. 测试一键成书API
    print("\n3. 测试一键成书API:")
    test_request = {
        "idea": "一个现代程序员穿越到修仙世界，用编程思维学习修仙",
        "target_chapters": 5,
        "auto_create_content": True,
        "title": "程序员修仙传"
    }
    
    try:
        print("  发送生成请求...")
        response = requests.post(
            f"{base_url}/api/v1/auto-novel/generate",
            headers={'Content-Type': 'application/json'},
            json=test_request,
            timeout=30  # 30秒超时
        )
        
        print(f"  状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"  ✅ 生成请求成功")
            print(f"  任务ID: {result.get('task_id')}")
            print(f"  消息: {result.get('message')}")
            
            # 测试进度查询
            task_id = result.get('task_id')
            if task_id:
                print(f"\n4. 测试进度查询:")
                for i in range(3):  # 查询3次进度
                    try:
                        progress_response = requests.get(
                            f"{base_url}/api/v1/auto-novel/progress/{task_id}",
                            timeout=10
                        )
                        
                        if progress_response.status_code == 200:
                            progress = progress_response.json()
                            print(f"  进度查询 {i+1}: {progress.get('stage')} - {progress.get('message')}")
                            
                            if progress.get('stage') == 'completed':
                                print(f"  ✅ 生成完成!")
                                break
                            elif progress.get('stage') == 'failed':
                                print(f"  ❌ 生成失败: {progress.get('message')}")
                                break
                        else:
                            print(f"  ❌ 进度查询失败: {progress_response.status_code}")
                            
                    except Exception as e:
                        print(f"  ❌ 进度查询异常: {e}")
                    
                    time.sleep(2)  # 等待2秒
                    
        else:
            print(f"  ❌ 生成请求失败: {response.status_code}")
            print(f"  响应: {response.text}")
            
            # 尝试解析错误信息
            try:
                error_data = response.json()
                print(f"  错误详情: {error_data.get('detail', '未知错误')}")
            except:
                pass
                
    except requests.exceptions.Timeout:
        print("  ❌ 请求超时，可能是网络问题或后端处理时间过长")
    except requests.exceptions.ConnectionError:
        print("  ❌ 连接失败，请检查后端服务状态")
    except Exception as e:
        print(f"  ❌ 请求异常: {e}")
    
    print("\n=== 测试完成 ===")

if __name__ == "__main__":
    test_auto_novel_api()
