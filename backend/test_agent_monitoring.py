"""
测试智能体监控数据修复效果
"""

import sqlite3
import json
from datetime import datetime

def test_agent_sessions_data():
    """测试智能体会话数据"""
    print("=== 测试智能体会话数据 ===")
    
    conn = sqlite3.connect('novel_database.db')
    cursor = conn.cursor()
    
    # 获取所有智能体会话
    cursor.execute('''
        SELECT novel_id, agent_type, status, created_at, completed_at, execution_time
        FROM agent_sessions 
        ORDER BY novel_id, created_at
    ''')
    
    sessions = cursor.fetchall()
    
    if sessions:
        print(f"找到 {len(sessions)} 个智能体会话:")
        
        current_novel = None
        for novel_id, agent_type, status, created_at, completed_at, execution_time in sessions:
            if current_novel != novel_id:
                # 获取小说标题
                cursor.execute('SELECT title FROM novels WHERE id = ?', (novel_id,))
                title_result = cursor.fetchone()
                title = title_result[0] if title_result else '未知'
                print(f"\n小说 {novel_id}: {title}")
                current_novel = novel_id
            
            # 格式化时间
            created_time = created_at.split('T')[1][:8] if 'T' in created_at else created_at
            completed_time = completed_at.split('T')[1][:8] if completed_at and 'T' in completed_at else '未完成'
            
            # 状态图标
            status_icon = "✅" if status == "completed" else "🔄" if status == "running" else "❌"
            
            print(f"  {status_icon} {agent_type} ({status}) - 开始: {created_time}, 完成: {completed_time}, 耗时: {execution_time}ms")
    else:
        print("❌ 没有找到智能体会话数据")
    
    conn.close()
    return len(sessions)

def test_pipeline_execution_data():
    """测试流水线执行数据"""
    print("\n=== 测试流水线执行数据 ===")
    
    try:
        # 导入流水线数据
        import sys
        import os
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        
        from app.api.v1.pipeline import pipeline_execution_data
        
        if pipeline_execution_data:
            print(f"找到 {len(pipeline_execution_data)} 个小说的流水线数据:")
            
            for novel_id, execution_data in pipeline_execution_data.items():
                print(f"\n小说 {novel_id}:")
                for execution_key, data in execution_data.items():
                    stage = data.get('stage', '未知')
                    agent = data.get('agent', '未知')
                    success = data.get('success', False)
                    executed_at = data.get('executed_at', '未知')
                    
                    # 格式化时间
                    if 'T' in executed_at:
                        time_part = executed_at.split('T')[1][:8]
                    else:
                        time_part = executed_at
                    
                    status_icon = "✅" if success else "❌"
                    print(f"  {status_icon} {stage} ({agent}) - {time_part}")
        else:
            print("❌ 没有找到流水线执行数据")
            
        return len(pipeline_execution_data)
        
    except Exception as e:
        print(f"❌ 获取流水线数据失败: {e}")
        return 0

def test_agent_monitor_api():
    """测试智能体监控API"""
    print("\n=== 测试智能体监控API ===")
    
    import requests
    
    # 获取有会话数据的小说ID
    conn = sqlite3.connect('novel_database.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT DISTINCT novel_id FROM agent_sessions LIMIT 1')
    result = cursor.fetchone()
    
    if not result:
        print("❌ 没有找到有会话数据的小说")
        conn.close()
        return False
    
    novel_id = result[0]
    conn.close()
    
    # 测试API
    base_url = "http://127.0.0.1:4649/api/v1"
    
    try:
        # 测试获取智能体数据
        response = requests.get(f"{base_url}/novels/{novel_id}/agent-data", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 智能体数据API正常工作")
            print(f"  找到 {len(data.get('agent_data', {}))} 种智能体数据")
            
            # 测试获取会话数据
            response2 = requests.get(f"{base_url}/novels/{novel_id}/agent-sessions", timeout=10)
            
            if response2.status_code == 200:
                sessions = response2.json()
                print(f"✅ 会话数据API正常工作")
                print(f"  找到 {len(sessions)} 个会话记录")
                return True
            else:
                print(f"❌ 会话数据API失败: {response2.status_code}")
                return False
        else:
            print(f"❌ 智能体数据API失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ API测试失败: {e}")
        return False

def analyze_monitoring_issues():
    """分析监控数据问题"""
    print("\n=== 分析监控数据问题 ===")
    
    # 统计数据
    sessions_count = test_agent_sessions_data()
    pipeline_count = test_pipeline_execution_data()
    api_works = test_agent_monitor_api()
    
    print(f"\n=== 问题分析结果 ===")
    
    if sessions_count == 0:
        print("❌ 问题1: 没有智能体会话数据")
        print("   原因: 一键成书过程中没有记录智能体执行状态")
        print("   修复: 需要在AgentCoordinator中添加会话记录")
    else:
        print(f"✅ 智能体会话数据正常 ({sessions_count} 个会话)")
    
    if pipeline_count == 0:
        print("❌ 问题2: 没有流水线执行数据")
        print("   原因: 流水线数据只存储在内存中，重启后丢失")
    else:
        print(f"✅ 流水线执行数据正常 ({pipeline_count} 个小说)")
    
    if not api_works:
        print("❌ 问题3: 智能体监控API不工作")
        print("   原因: 后端服务器可能没有运行或API有问题")
    else:
        print("✅ 智能体监控API正常工作")
    
    # 给出修复建议
    print(f"\n=== 修复建议 ===")
    if sessions_count == 0:
        print("1. 运行一次一键成书测试，验证会话记录功能")
    if pipeline_count == 0:
        print("2. 流水线数据会在下次生成时自动创建")
    if not api_works:
        print("3. 确保后端服务器正在运行")

if __name__ == "__main__":
    print("开始测试智能体监控数据修复效果...")
    analyze_monitoring_issues()
    print("\n🎉 测试完成！")
