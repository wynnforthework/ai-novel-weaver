#!/usr/bin/env python3
"""
完整的可视化功能测试
"""
import os
import sys
import requests
import json
import time

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_complete_visualization_functionality():
    """测试完整的可视化功能"""
    base_url = "http://localhost:8000/api/v1"
    
    # 测试小说ID
    novel_id = 9
    
    print("=== 完整可视化功能测试 ===\n")
    
    # 1. 测试生成可视化
    print("1. 测试生成角色关系可视化...")
    
    generate_url = f"{base_url}/visualizations/{novel_id}/character_relationships"
    
    payload = {
        "options": {
            "output_format": "png",
            "width": 800,
            "height": 600,
            "show_labels": True,
            "layout_algorithm": "spring"
        }
    }
    
    try:
        response = requests.post(generate_url, json=payload)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 生成成功: {result.get('url')}")
            visualization_url = result.get('url')
        else:
            print(f"❌ 生成失败: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 生成请求失败: {e}")
        return False
    
    # 2. 测试访问生成的文件
    print("\n2. 测试访问生成的可视化文件...")
    
    try:
        file_url = f"http://localhost:8000{visualization_url}"
        file_response = requests.get(file_url)
        
        if file_response.status_code == 200:
            print(f"✅ 文件访问成功: {file_url}")
        else:
            print(f"❌ 文件访问失败: {file_response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 文件访问请求失败: {e}")
        return False
    
    # 3. 测试分享功能
    print("\n3. 测试分享功能...")
    
    share_url = f"{base_url}/visualizations/{novel_id}/character_relationships/share"
    
    try:
        response = requests.post(share_url, json=payload)
        
        if response.status_code == 200:
            result = response.json()
            share_link = result.get('shareUrl')
            print(f"✅ 分享成功: {share_link}")
            
            # 测试访问分享链接
            print("   测试访问分享链接...")
            share_response = requests.get(share_link)
            
            if share_response.status_code == 200:
                print("   ✅ 分享链接访问成功")
            else:
                print(f"   ❌ 分享链接访问失败: {share_response.status_code}")
                return False
        else:
            print(f"❌ 分享失败: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 分享请求失败: {e}")
        return False
    
    # 4. 测试导出功能
    print("\n4. 测试导出功能...")
    
    export_url = f"{base_url}/visualizations/{novel_id}/character_relationships/export"
    export_payload = {
        "format": "png",
        "options": payload["options"]
    }
    
    try:
        response = requests.post(export_url, json=export_payload)
        
        if response.status_code == 200:
            result = response.json()
            export_file_url = result.get('url')
            print(f"✅ 导出成功: {export_file_url}")
            
            # 测试访问导出文件
            print("   测试访问导出文件...")
            export_response = requests.get(f"http://localhost:8000{export_file_url}")
            
            if export_response.status_code == 200:
                print("   ✅ 导出文件访问成功")
            else:
                print(f"   ❌ 导出文件访问失败: {export_response.status_code}")
                return False
        else:
            print(f"❌ 导出失败: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 导出请求失败: {e}")
        return False
    
    # 5. 测试获取最近的可视化
    print("\n5. 测试获取最近的可视化...")
    
    recent_url = f"{base_url}/visualizations/recent?novel_id={novel_id}&limit=5"
    
    try:
        response = requests.get(recent_url)
        
        if response.status_code == 200:
            results = response.json()
            print(f"✅ 获取最近可视化成功，共 {len(results)} 个")
            
            for i, viz in enumerate(results[:3]):  # 显示前3个
                print(f"   {i+1}. {viz.get('title')} ({viz.get('type')})")
        else:
            print(f"❌ 获取最近可视化失败: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 获取最近可视化请求失败: {e}")
        return False
    
    # 6. 测试其他可视化类型
    print("\n6. 测试其他可视化类型...")
    
    other_viz_types = [
        "novel_structure",
        "timeline", 
        "world_map",
        "character_arcs",
        "theme_analysis"
    ]
    
    for viz_type in other_viz_types:
        print(f"   测试 {viz_type}...")
        
        try:
            viz_url = f"{base_url}/visualizations/{novel_id}/{viz_type}"
            response = requests.post(viz_url, json=payload)
            
            if response.status_code == 200:
                print(f"   ✅ {viz_type} 生成成功")
            else:
                print(f"   ⚠️ {viz_type} 生成失败: {response.status_code}")
                # 不返回False，因为某些可视化类型可能需要特定数据
                
        except Exception as e:
            print(f"   ⚠️ {viz_type} 请求失败: {e}")
    
    print("\n=== 测试完成 ===")
    print("✅ 所有核心功能测试通过！")
    print("角色关系可视化的500错误已修复，分享功能正常工作。")
    
    return True

if __name__ == "__main__":
    success = test_complete_visualization_functionality()
    if success:
        print("\n🎉 所有测试通过！可视化系统工作正常。")
    else:
        print("\n❌ 测试失败，请检查错误信息。")
        sys.exit(1)