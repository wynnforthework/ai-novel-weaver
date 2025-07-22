"""
测试可视化API
"""

import requests
import json

def test_visualization_api():
    """测试可视化API是否正常工作"""
    print("=== 测试可视化API ===")
    
    base_url = "http://127.0.0.1:4649/api/v1"
    
    # 测试小说ID 24的角色关系可视化
    novel_id = 24
    visualization_type = "character_relationships"
    
    url = f"{base_url}/visualizations/{novel_id}/{visualization_type}"
    
    # 请求数据
    request_data = {
        "options": {
            "output_format": "png",
            "width": 800,
            "height": 600,
            "dpi": 100
        }
    }
    
    print(f"请求URL: {url}")
    print(f"请求数据: {json.dumps(request_data, indent=2)}")
    
    try:
        response = requests.post(url, json=request_data, timeout=30)
        
        print(f"响应状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ 可视化API正常工作")
            print(f"结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
        elif response.status_code == 404:
            print("❌ 404错误 - API路由不存在或小说不存在")
            print(f"响应内容: {response.text}")
        elif response.status_code == 500:
            print("❌ 500错误 - 服务器内部错误")
            print(f"响应内容: {response.text}")
        else:
            print(f"❌ 其他错误: {response.status_code}")
            print(f"响应内容: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ 连接错误 - 后端服务器可能没有运行")
    except requests.exceptions.Timeout:
        print("❌ 请求超时")
    except Exception as e:
        print(f"❌ 请求失败: {e}")

def test_novel_exists():
    """测试小说是否存在"""
    print("\n=== 测试小说是否存在 ===")
    
    base_url = "http://127.0.0.1:4649/api/v1"
    novel_id = 24
    
    url = f"{base_url}/novels/{novel_id}"
    
    try:
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            novel = response.json()
            print(f"✅ 小说存在: {novel.get('title', '未知标题')}")
            return True
        elif response.status_code == 404:
            print("❌ 小说不存在")
            return False
        else:
            print(f"❌ 获取小说信息失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return False

def test_available_novels():
    """测试可用的小说列表"""
    print("\n=== 测试可用的小说列表 ===")
    
    base_url = "http://127.0.0.1:4649/api/v1"
    url = f"{base_url}/novels"
    
    try:
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            novels = response.json()
            print(f"✅ 找到 {len(novels)} 个小说:")
            for novel in novels[:5]:  # 只显示前5个
                print(f"  - ID: {novel.get('id')}, 标题: {novel.get('title', '未知')}")
            
            if len(novels) > 5:
                print(f"  ... 还有 {len(novels) - 5} 个小说")
                
            return novels
        else:
            print(f"❌ 获取小说列表失败: {response.status_code}")
            return []
            
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return []

if __name__ == "__main__":
    print("开始测试可视化API...")
    
    # 测试小说是否存在
    novel_exists = test_novel_exists()
    
    # 如果小说不存在，获取可用的小说列表
    if not novel_exists:
        novels = test_available_novels()
        if novels:
            # 使用第一个可用的小说进行测试
            first_novel = novels[0]
            print(f"\n使用小说 {first_novel['id']} 进行测试...")
            # 这里可以修改novel_id重新测试
    
    # 测试可视化API
    test_visualization_api()
    
    print("\n=== 测试完成 ===")
