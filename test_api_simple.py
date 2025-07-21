#!/usr/bin/env python3
"""
简单的API测试脚本
"""

import json
from datetime import datetime
import urllib.request
import urllib.parse
import urllib.error

def test_api_endpoints():
    """测试API端点"""
    print("🌐 测试API端点")
    
    base_url = "http://localhost:8000"
    novel_id = 16
    
    # 1. 测试健康检查
    print("1. 测试后端健康状态...")
    try:
        with urllib.request.urlopen(f"{base_url}/health", timeout=10) as response:
            if response.status == 200:
                print("   ✅ 后端服务正常运行")
            else:
                print(f"   ❌ 后端服务异常: {response.status}")
                return False
    except Exception as e:
        print(f"   ❌ 后端服务连接失败: {e}")
        return False
    
    # 2. 测试保存执行数据
    print("2. 测试保存流水线执行数据...")
    
    execution_data = {
        "test_agent_step": {
            "stage": "test",
            "agent": "TestAgent",
            "inputs": {"test": "input"},
            "result": {"test": "result"},
            "executed_at": datetime.now().isoformat(),
            "success": True
        }
    }
    
    try:
        # 准备POST数据
        data = json.dumps(execution_data).encode('utf-8')
        
        # 创建请求
        req = urllib.request.Request(
            f"{base_url}/api/v1/novels/{novel_id}/pipeline/update-execution-data",
            data=data,
            headers={'Content-Type': 'application/json'}
        )
        
        with urllib.request.urlopen(req, timeout=30) as response:
            if response.status == 200:
                print("   ✅ 执行数据保存成功")
            else:
                print(f"   ❌ 执行数据保存失败: {response.status}")
                return False
                
    except urllib.error.HTTPError as e:
        print(f"   ❌ HTTP错误: {e.code} - {e.reason}")
        try:
            error_body = e.read().decode('utf-8')
            print(f"   错误详情: {error_body}")
        except:
            pass
        return False
    except Exception as e:
        print(f"   ❌ 保存请求失败: {e}")
        return False
    
    # 3. 测试获取执行数据
    print("3. 测试获取流水线执行数据...")
    
    try:
        with urllib.request.urlopen(f"{base_url}/api/v1/novels/{novel_id}/pipeline/execution-data", timeout=10) as response:
            if response.status == 200:
                data = json.loads(response.read().decode('utf-8'))
                print("   ✅ 执行数据获取成功")
                print(f"   📊 小说ID: {data.get('novel_id')}")
                print(f"   📊 执行步骤数: {len(data.get('execution_data', {}))}")
                print(f"   📊 最后更新: {data.get('last_updated')}")
                
                # 显示执行步骤
                execution_data = data.get('execution_data', {})
                if execution_data:
                    print("   📋 执行步骤:")
                    for step_key, step_data in execution_data.items():
                        agent = step_data.get('agent', 'Unknown')
                        stage = step_data.get('stage', 'Unknown')
                        success = step_data.get('success', False)
                        status_icon = "✅" if success else "❌"
                        print(f"     {status_icon} {step_key}: {agent} ({stage})")
                else:
                    print("   📋 没有执行步骤数据")
                
                return True
            else:
                print(f"   ❌ 执行数据获取失败: {response.status}")
                return False
                
    except urllib.error.HTTPError as e:
        print(f"   ❌ HTTP错误: {e.code} - {e.reason}")
        if e.code == 404:
            print("   💡 这可能意味着:")
            print("     1. API路由配置有问题")
            print("     2. 没有该小说ID的执行数据")
            print("     3. 后端服务没有正确启动")
        try:
            error_body = e.read().decode('utf-8')
            print(f"   错误详情: {error_body}")
        except:
            pass
        return False
    except Exception as e:
        print(f"   ❌ 获取请求失败: {e}")
        return False

def test_alternative_routes():
    """测试可能的替代路由"""
    print("\n🔍 测试可能的替代路由")
    
    base_url = "http://localhost:8000"
    novel_id = 16
    
    # 可能的路由变体
    possible_routes = [
        f"/api/v1/novels/{novel_id}/pipeline/execution-data",
        f"/api/v1/pipeline/novels/{novel_id}/pipeline/execution-data",
        f"/api/v1/pipeline/{novel_id}/execution-data",
        f"/api/v1/novels/{novel_id}/execution-data",
    ]
    
    for route in possible_routes:
        print(f"   测试路由: {route}")
        try:
            with urllib.request.urlopen(f"{base_url}{route}", timeout=5) as response:
                if response.status == 200:
                    print(f"     ✅ 路由有效: {route}")
                    return route
                else:
                    print(f"     ❌ 状态码: {response.status}")
        except urllib.error.HTTPError as e:
            print(f"     ❌ HTTP错误: {e.code}")
        except Exception as e:
            print(f"     ❌ 连接错误: {e}")
    
    print("   ❌ 没有找到有效的路由")
    return None

def test_api_docs():
    """测试API文档端点"""
    print("\n📚 测试API文档")
    
    base_url = "http://localhost:8000"
    
    try:
        with urllib.request.urlopen(f"{base_url}/docs", timeout=10) as response:
            if response.status == 200:
                print("   ✅ API文档可访问: http://localhost:8000/docs")
                print("   💡 建议在浏览器中查看API文档确认路由配置")
                return True
            else:
                print(f"   ❌ API文档访问失败: {response.status}")
                return False
    except Exception as e:
        print(f"   ❌ API文档连接失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 开始简单API测试")
    print("=" * 50)
    
    # 测试API端点
    api_ok = test_api_endpoints()
    
    # 如果失败，测试替代路由
    if not api_ok:
        alternative_route = test_alternative_routes()
        if alternative_route:
            print(f"\n💡 找到有效路由: {alternative_route}")
        
    # 测试API文档
    docs_ok = test_api_docs()
    
    print("\n" + "=" * 50)
    print("🎯 测试结果:")
    print(f"   🌐 API端点: {'✅ 正常' if api_ok else '❌ 异常'}")
    print(f"   📚 API文档: {'✅ 可访问' if docs_ok else '❌ 不可访问'}")
    
    if not api_ok:
        print("\n💡 故障排除建议:")
        print("1. 确认后端服务正在运行: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
        print("2. 检查API路由配置是否正确")
        print("3. 查看后端日志确认错误信息")
        print("4. 访问 http://localhost:8000/docs 查看可用的API端点")
        print("5. 重启后端服务以确保配置更改生效")

if __name__ == "__main__":
    main()
