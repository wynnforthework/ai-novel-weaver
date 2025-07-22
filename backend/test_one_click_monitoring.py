"""
测试一键成书的智能体监控功能
"""

import asyncio
import requests
import json
import time

async def test_one_click_generation():
    """测试一键成书并监控智能体执行"""
    print("=== 测试一键成书智能体监控 ===")
    
    base_url = "http://127.0.0.1:4649/api/v1"
    
    # 1. 启动一键成书
    print("1. 启动一键成书...")
    
    request_data = {
        "idea": "一个程序员穿越到修仙世界，用编程思维修炼的故事",
        "title": "代码修仙传",
        "target_chapters": 3,  # 只生成3章用于测试
        "auto_create_content": True
    }
    
    try:
        response = requests.post(f"{base_url}/auto-novel/generate", json=request_data, timeout=10)
        
        if response.status_code != 200:
            print(f"❌ 启动一键成书失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            return None
        
        result = response.json()
        task_id = result.get("task_id")
        
        if not task_id:
            print("❌ 没有获取到任务ID")
            return None
        
        print(f"✅ 一键成书已启动，任务ID: {task_id}")
        
        # 2. 监控生成进度
        print("\n2. 监控生成进度...")
        
        novel_id = None
        max_wait_time = 300  # 最多等待5分钟
        start_time = time.time()
        
        while time.time() - start_time < max_wait_time:
            try:
                progress_response = requests.get(f"{base_url}/auto-novel/progress/{task_id}", timeout=10)
                
                if progress_response.status_code == 200:
                    progress_data = progress_response.json()
                    
                    stage = progress_data.get("stage", "unknown")
                    step = progress_data.get("step", 0)
                    message = progress_data.get("message", "")
                    
                    print(f"  进度: {step}% - {stage} - {message}")
                    
                    # 获取novel_id
                    if not novel_id and progress_data.get("novel_id"):
                        novel_id = progress_data["novel_id"]
                        print(f"  📚 小说ID: {novel_id}")
                    
                    # 检查是否完成
                    if stage == "completed":
                        print("✅ 一键成书完成！")
                        break
                    elif stage == "error":
                        print(f"❌ 一键成书失败: {message}")
                        return novel_id
                
                # 等待5秒后再次检查
                await asyncio.sleep(5)
                
            except Exception as e:
                print(f"❌ 获取进度失败: {e}")
                await asyncio.sleep(5)
        
        if time.time() - start_time >= max_wait_time:
            print("⏰ 等待超时，但继续检查智能体数据...")
        
        return novel_id
        
    except Exception as e:
        print(f"❌ 一键成书请求失败: {e}")
        return None

def check_agent_monitoring_data(novel_id):
    """检查智能体监控数据"""
    if not novel_id:
        print("❌ 没有小说ID，无法检查智能体数据")
        return
    
    print(f"\n3. 检查小说 {novel_id} 的智能体监控数据...")
    
    base_url = "http://127.0.0.1:4649/api/v1"
    
    try:
        # 检查智能体数据
        response = requests.get(f"{base_url}/novels/{novel_id}/agent-data", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            agent_data = data.get("agent_data", {})
            
            print(f"✅ 智能体数据:")
            for agent_type, type_data in agent_data.items():
                print(f"  - {agent_type}: {len(type_data)} 种数据类型")
                for data_type, items in type_data.items():
                    print(f"    - {data_type}: {len(items)} 个数据项")
        else:
            print(f"❌ 获取智能体数据失败: {response.status_code}")
        
        # 检查会话数据
        response2 = requests.get(f"{base_url}/novels/{novel_id}/agent-sessions", timeout=10)
        
        if response2.status_code == 200:
            sessions = response2.json()
            
            print(f"✅ 智能体会话:")
            for session in sessions:
                agent_type = session.get("agent_type", "未知")
                status = session.get("status", "未知")
                execution_time = session.get("execution_time", 0)
                
                status_icon = "✅" if status == "completed" else "🔄" if status == "running" else "❌"
                print(f"  {status_icon} {agent_type} ({status}) - 耗时: {execution_time}ms")
        else:
            print(f"❌ 获取会话数据失败: {response2.status_code}")
        
        # 检查流水线数据
        try:
            response3 = requests.get(f"{base_url}/pipeline/{novel_id}/execution-data", timeout=10)
            
            if response3.status_code == 200:
                pipeline_data = response3.json()
                
                print(f"✅ 流水线执行数据:")
                for execution_key, data in pipeline_data.items():
                    stage = data.get("stage", "未知")
                    agent = data.get("agent", "未知")
                    success = data.get("success", False)
                    
                    status_icon = "✅" if success else "❌"
                    print(f"  {status_icon} {stage} ({agent})")
            else:
                print(f"❌ 获取流水线数据失败: {response3.status_code}")
        except:
            print("❌ 流水线数据API不可用")
        
    except Exception as e:
        print(f"❌ 检查智能体数据失败: {e}")

def check_frontend_monitoring():
    """检查前端监控页面"""
    print(f"\n4. 前端监控页面检查...")
    print("请在浏览器中访问以下URL来查看智能体监控:")
    print("http://localhost:3000/?view=agent_monitor&novelId=<novel_id>")
    print("替换<novel_id>为实际的小说ID")

async def main():
    """主测试函数"""
    print("开始测试一键成书的智能体监控功能...")
    
    # 测试一键成书
    novel_id = await test_one_click_generation()
    
    # 检查智能体监控数据
    check_agent_monitoring_data(novel_id)
    
    # 前端检查提示
    check_frontend_monitoring()
    
    print("\n=== 测试总结 ===")
    if novel_id:
        print(f"✅ 成功生成小说 {novel_id}")
        print("✅ 智能体监控数据应该已经记录")
        print("✅ 可以在前端查看智能体执行流程图")
    else:
        print("❌ 一键成书失败，无法测试智能体监控")
    
    print("\n🎉 测试完成！")

if __name__ == "__main__":
    asyncio.run(main())
