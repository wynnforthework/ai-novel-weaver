#!/usr/bin/env python3
"""
测试拆书分析API修复
"""

import requests
import json

def test_analyze_api():
    """测试分析API"""
    
    # 测试数据
    test_data = {
        "analysis_id": "test-123",
        "analysis_type": "full"
    }
    
    try:
        # 发送POST请求
        response = requests.post(
            "http://localhost:8000/api/v1/book-analysis/analyze",
            headers={"Content-Type": "application/json"},
            data=json.dumps(test_data)
        )
        
        print(f"状态码: {response.status_code}")
        print(f"响应内容: {response.text}")
        
        if response.status_code == 200:
            print("✅ API调用成功")
        else:
            print("❌ API调用失败")
            
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到服务器，请确保后端服务器正在运行")
    except Exception as e:
        print(f"❌ 发生错误: {e}")

if __name__ == "__main__":
    test_analyze_api() 