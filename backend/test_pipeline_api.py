"""
测试流水线API
"""

import requests
import json

def test_pipeline_execution_data_api():
    """测试流水线执行数据API"""
    print("=== 测试流水线执行数据API ===")
    
    base_url = "http://127.0.0.1:4649/api/v1"
    
    # 测试有会话数据的小说
    novel_ids = [1, 12, 13, 14, 22, 23]
    
    for novel_id in novel_ids:
        print(f"\n测试小说 {novel_id}:")
        
        try:
            # 测试流水线执行数据API
            response = requests.get(f"{base_url}/novels/{novel_id}/pipeline/execution-data", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                execution_data = data.get("execution_data", {})
                
                print(f"  ✅ API响应成功")
                print(f"  📊 执行数据: {len(execution_data)} 个执行记录")
                
                # 显示执行记录详情
                for exec_key, exec_data in execution_data.items():
                    agent_name = exec_data.get("agent_name", "未知")
                    stage = exec_data.get("stage", "未知")
                    status = exec_data.get("status", "未知")
                    
                    status_icon = "✅" if status == "completed" else "🔄" if status == "running" else "⏳"
                    print(f"    {status_icon} {agent_name} ({stage}) - {status}")
                
                # 如果有真实数据，说明修复成功
                if execution_data and any("config_architect" in key for key in execution_data.keys()):
                    print(f"  🎉 发现真实的智能体执行数据！")
                    return True
                    
            else:
                print(f"  ❌ API请求失败: {response.status_code}")
                print(f"  错误信息: {response.text}")
                
        except Exception as e:
            print(f"  ❌ 请求异常: {e}")
    
    return False

def test_agent_sessions_api():
    """测试智能体会话API"""
    print("\n=== 测试智能体会话API ===")
    
    base_url = "http://127.0.0.1:4649/api/v1"
    
    # 测试有会话数据的小说
    novel_ids = [1, 12, 13, 14, 22, 23]
    
    for novel_id in novel_ids:
        print(f"\n测试小说 {novel_id}:")
        
        try:
            # 测试智能体会话API
            response = requests.get(f"{base_url}/novels/{novel_id}/agent-sessions", timeout=10)
            
            if response.status_code == 200:
                sessions = response.json()
                
                print(f"  ✅ API响应成功")
                print(f"  📊 会话数据: {len(sessions)} 个会话记录")
                
                # 显示会话详情
                for session in sessions:
                    agent_type = session.get("agent_type", "未知")
                    status = session.get("status", "未知")
                    execution_time = session.get("execution_time", 0)
                    
                    status_icon = "✅" if status == "completed" else "🔄" if status == "running" else "❌"
                    print(f"    {status_icon} {agent_type} ({status}) - 耗时: {execution_time}ms")
                    
            else:
                print(f"  ❌ API请求失败: {response.status_code}")
                
        except Exception as e:
            print(f"  ❌ 请求异常: {e}")

def test_frontend_agent_monitor():
    """测试前端智能体监控组件使用的API"""
    print("\n=== 测试前端智能体监控API ===")
    
    base_url = "http://127.0.0.1:4649/api/v1"
    novel_id = 1  # 使用有数据的小说
    
    print(f"测试小说 {novel_id} 的前端API调用:")
    
    try:
        # 模拟前端AgentMonitor组件的API调用
        url = f"{base_url}/novels/{novel_id}/pipeline/execution-data"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            print(f"  ✅ 前端API调用成功")
            print(f"  📊 返回数据结构:")
            print(f"    - novel_id: {data.get('novel_id')}")
            print(f"    - execution_data: {len(data.get('execution_data', {}))} 个执行记录")
            print(f"    - last_updated: {data.get('last_updated')}")
            
            # 检查数据格式是否符合前端期望
            execution_data = data.get("execution_data", {})
            if execution_data:
                first_key = list(execution_data.keys())[0]
                first_exec = execution_data[first_key]
                
                print(f"  📋 执行记录格式检查:")
                required_fields = ["id", "agent_name", "stage", "status", "started_at"]
                for field in required_fields:
                    if field in first_exec:
                        print(f"    ✅ {field}: {first_exec[field]}")
                    else:
                        print(f"    ❌ {field}: 缺失")
                        
                return True
            else:
                print(f"  ⚠️ 没有执行数据")
                return False
                
        else:
            print(f"  ❌ 前端API调用失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"  ❌ 前端API调用异常: {e}")
        return False

def main():
    """主测试函数"""
    print("开始测试智能体监控API修复效果...")
    
    # 测试各个API
    pipeline_works = test_pipeline_execution_data_api()
    test_agent_sessions_api()
    frontend_works = test_frontend_agent_monitor()
    
    print(f"\n=== 测试总结 ===")
    
    if pipeline_works:
        print("✅ 流水线执行数据API修复成功")
        print("✅ 真实的智能体执行数据已可获取")
    else:
        print("❌ 流水线执行数据API仍有问题")
    
    if frontend_works:
        print("✅ 前端智能体监控API正常工作")
        print("✅ 前端应该能正确显示智能体执行状态")
    else:
        print("❌ 前端智能体监控API有问题")
    
    print(f"\n🎯 修复状态:")
    if pipeline_works and frontend_works:
        print("🎉 智能体监控数据问题已完全修复！")
        print("📱 现在可以在前端查看真实的智能体执行流程图")
    else:
        print("⚠️ 还有部分问题需要解决")
    
    print(f"\n📖 使用说明:")
    print("1. 在浏览器中访问: http://localhost:3000/?view=agent_monitor&novelId=1")
    print("2. 查看智能体执行流程图和时间线")
    print("3. 点击智能体节点查看详细信息")

if __name__ == "__main__":
    main()
