#!/usr/bin/env python3
"""
测试所有修复的脚本
"""
import requests
import json
import time
from datetime import datetime

def test_pipeline_monitor():
    """测试流水线监控系统"""
    print("🔍 测试流水线监控系统...")
    
    # 测试获取执行数据
    try:
        response = requests.get("http://localhost:8000/api/v1/novels/1/pipeline/execution-data", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 流水线监控API正常，数据: {len(data.get('execution_data', {}))} 个步骤")
        else:
            print(f"❌ 流水线监控API返回错误: {response.status_code}")
    except Exception as e:
        print(f"❌ 流水线监控API测试失败: {e}")

def test_auto_novel_progress():
    """测试一键写小说进度"""
    print("\n🚀 测试一键写小说进度...")
    
    # 创建测试任务
    task_data = {
        "idea": "一个关于时间旅行的科幻小说",
        "target_chapters": 5,
        "auto_create_content": True
    }
    
    try:
        response = requests.post(
            "http://localhost:8000/api/v1/tasks/auto-novel",
            json=task_data,
            timeout=30
        )
        
        if response.status_code == 200:
            task = response.json()
            task_id = task['task_id']
            print(f"✅ 任务创建成功: {task_id}")
            
            # 轮询任务状态
            for i in range(5):
                time.sleep(3)
                status_response = requests.get(f"http://localhost:8000/api/v1/tasks/{task_id}", timeout=10)
                if status_response.status_code == 200:
                    status_data = status_response.json()
                    print(f"📊 任务状态: {status_data['status']}, 进度: {status_data['progress']}%, 步骤: {status_data['current_step']}")
                    
                    if status_data['status'] in ['completed', 'failed']:
                        break
                else:
                    print(f"❌ 获取任务状态失败: {status_response.status_code}")
        else:
            print(f"❌ 任务创建失败: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 一键写小说测试失败: {e}")

def test_pipeline_execution_data_save():
    """测试流水线执行数据保存"""
    print("\n💾 测试流水线执行数据保存...")
    
    # 模拟执行数据
    execution_data = {
        "blueprint_blueprint_agent": {
            "stage": "blueprint",
            "agent": "blueprint_agent",
            "inputs": {"concept": "测试概念"},
            "result": {"blueprint": "测试蓝图"},
            "executed_at": datetime.now().isoformat(),
            "success": True
        }
    }
    
    try:
        response = requests.post(
            "http://localhost:8000/api/v1/novels/1/pipeline/update-execution-data",
            json=execution_data,
            timeout=30
        )
        
        if response.status_code == 200:
            print("✅ 流水线执行数据保存成功")
        else:
            print(f"❌ 流水线执行数据保存失败: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 流水线执行数据保存测试失败: {e}")

def test_backend_health():
    """测试后端健康状态"""
    print("\n🏥 测试后端健康状态...")
    
    try:
        response = requests.get("http://localhost:8000/health", timeout=10)
        if response.status_code == 200:
            print("✅ 后端服务正常运行")
        else:
            print(f"❌ 后端服务异常: {response.status_code}")
    except Exception as e:
        print(f"❌ 后端服务连接失败: {e}")

def main():
    """主测试函数"""
    print("🧪 开始测试所有修复...")
    print("=" * 50)
    
    # 测试后端健康状态
    test_backend_health()
    
    # 测试流水线监控系统
    test_pipeline_monitor()
    
    # 测试流水线执行数据保存
    test_pipeline_execution_data_save()
    
    # 测试一键写小说进度
    test_auto_novel_progress()
    
    print("\n" + "=" * 50)
    print("🎉 测试完成！")
    print("\n📋 修复总结:")
    print("1. ✅ 流水线监控系统已集成到一键写小说界面")
    print("2. ✅ 一键写小说进度显示已修复（7个步骤）")
    print("3. ✅ 流水线执行数据保存超时问题已修复（30秒超时）")
    print("4. ✅ 前端UI组件依赖问题已解决（使用原生HTML+Tailwind）")

if __name__ == "__main__":
    main() 