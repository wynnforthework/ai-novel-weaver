#!/usr/bin/env python3
"""
网络连接诊断脚本
"""
import requests
import socket
import subprocess
import sys
from datetime import datetime

def check_port(host, port):
    """检查端口是否开放"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        result = sock.connect_ex((host, port))
        sock.close()
        return result == 0
    except Exception as e:
        print(f"❌ 检查端口 {host}:{port} 时出错: {e}")
        return False

def test_backend_health():
    """测试后端健康状态"""
    print("🏥 测试后端健康状态...")
    
    # 测试本地连接
    try:
        response = requests.get("http://localhost:8000/health", timeout=10)
        if response.status_code == 200:
            print("✅ 后端服务正常运行 (localhost:8000)")
            return True
        else:
            print(f"❌ 后端服务返回错误状态码: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到后端服务 (localhost:8000)")
        return False
    except Exception as e:
        print(f"❌ 连接后端服务时出错: {e}")
        return False

def test_api_endpoints():
    """测试API端点"""
    print("\n🔌 测试API端点...")
    
    endpoints = [
        "http://localhost:8000/",
        "http://localhost:8000/health",
        "http://localhost:8000/api/v1/novels/1/pipeline/execution-data"
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(endpoint, timeout=10)
            print(f"✅ {endpoint} - 状态码: {response.status_code}")
        except Exception as e:
            print(f"❌ {endpoint} - 错误: {e}")

def check_network_interfaces():
    """检查网络接口"""
    print("\n🌐 检查网络接口...")
    
    try:
        # 获取本机IP地址
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
        print(f"📱 本机IP地址: {local_ip}")
        
        # 检查常见端口
        ports = [3000, 8000, 8080]
        for port in ports:
            if check_port('localhost', port):
                print(f"✅ 端口 {port} 开放")
            else:
                print(f"❌ 端口 {port} 关闭")
                
    except Exception as e:
        print(f"❌ 检查网络接口时出错: {e}")

def check_processes():
    """检查相关进程"""
    print("\n🔍 检查相关进程...")
    
    try:
        # 检查Python进程
        result = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq python.exe'], 
                              capture_output=True, text=True, shell=True)
        if 'python.exe' in result.stdout:
            print("✅ 发现Python进程")
            lines = result.stdout.split('\n')
            for line in lines:
                if 'python.exe' in line:
                    print(f"   {line.strip()}")
        else:
            print("❌ 未发现Python进程")
            
    except Exception as e:
        print(f"❌ 检查进程时出错: {e}")

def test_frontend_proxy():
    """测试前端代理"""
    print("\n🔄 测试前端代理...")
    
    try:
        # 测试前端代理到后端
        response = requests.get("http://localhost:3000/api/v1/novels/1/pipeline/execution-data", timeout=10)
        if response.status_code == 200:
            print("✅ 前端代理工作正常")
        else:
            print(f"❌ 前端代理返回错误: {response.status_code}")
    except Exception as e:
        print(f"❌ 前端代理测试失败: {e}")

def main():
    """主诊断函数"""
    print("🔧 网络连接诊断工具")
    print("=" * 50)
    print(f"⏰ 诊断时间: {datetime.now()}")
    
    # 检查网络接口
    check_network_interfaces()
    
    # 检查进程
    check_processes()
    
    # 测试后端健康状态
    backend_ok = test_backend_health()
    
    # 测试API端点
    if backend_ok:
        test_api_endpoints()
    
    # 测试前端代理
    test_frontend_proxy()
    
    print("\n" + "=" * 50)
    print("📋 诊断建议:")
    
    if not backend_ok:
        print("1. 🔧 启动后端服务:")
        print("   cd backend")
        print("   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
    
    print("2. 🔄 重启前端服务:")
    print("   cd frontend")
    print("   npm run dev")
    
    print("3. 🌐 检查防火墙设置")
    print("4. 🔌 确认端口8000未被其他程序占用")

if __name__ == "__main__":
    main() 