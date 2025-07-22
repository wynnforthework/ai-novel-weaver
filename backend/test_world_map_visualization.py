"""
测试世界地图可视化修复效果
"""

import requests
import json
import sqlite3

def test_world_map_api():
    """测试世界地图可视化API"""
    print("=== 测试世界地图可视化API ===")
    
    base_url = "http://127.0.0.1:4649/api/v1"
    
    # 测试有数据的小说
    novel_ids = [1, 12, 13, 14, 22, 23]
    
    for novel_id in novel_ids:
        print(f"\n测试小说 {novel_id}:")
        
        try:
            # 测试世界地图可视化API
            request_data = {
                "options": {
                    "output_format": "png",
                    "width": 800,
                    "height": 600,
                    "dpi": 100,
                    "show_locations": True,
                    "show_paths": True,
                    "show_regions": True
                }
            }
            
            response = requests.post(f"{base_url}/visualizations/{novel_id}/world_map", 
                                   json=request_data, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                print(f"  ✅ 世界地图生成成功!")
                print(f"  📊 结果: {result.get('title', '未知标题')}")
                print(f"  📁 文件: {result.get('url', '未知路径')}")
                print(f"  📝 描述: {result.get('description', '无描述')}")
                return True
                
            elif response.status_code == 500:
                print(f"  ❌ 服务器错误: {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"  错误详情: {error_data.get('detail', response.text)}")
                except:
                    print(f"  错误信息: {response.text}")
            else:
                print(f"  ❌ API请求失败: {response.status_code}")
                print(f"  错误信息: {response.text}")
                
        except Exception as e:
            print(f"  ❌ 请求异常: {e}")
    
    return False

def check_location_data():
    """检查位置数据"""
    print("\n=== 检查位置数据 ===")
    
    conn = sqlite3.connect('novel_database.db')
    cursor = conn.cursor()
    
    # 检查locations表
    try:
        cursor.execute('SELECT novel_id, COUNT(*) as location_count FROM locations GROUP BY novel_id')
        location_stats = cursor.fetchall()
        
        if location_stats:
            print("数据库中的位置数据:")
            for novel_id, count in location_stats:
                cursor.execute('SELECT title FROM novels WHERE id = ?', (novel_id,))
                title_result = cursor.fetchone()
                title = title_result[0] if title_result else '未知'
                print(f"  小说 {novel_id} ({title}): {count} 个位置")
        else:
            print("❌ 数据库中没有位置数据")
            
    except Exception as e:
        print(f"❌ 查询位置数据失败: {e}")
    
    # 检查world_states表
    try:
        cursor.execute('SELECT novel_id, COUNT(*) as state_count FROM world_states GROUP BY novel_id')
        world_stats = cursor.fetchall()
        
        if world_stats:
            print("\n数据库中的世界状态数据:")
            for novel_id, count in world_stats:
                cursor.execute('SELECT title FROM novels WHERE id = ?', (novel_id,))
                title_result = cursor.fetchone()
                title = title_result[0] if title_result else '未知'
                print(f"  小说 {novel_id} ({title}): {count} 个世界状态")
        else:
            print("❌ 数据库中没有世界状态数据")
            
    except Exception as e:
        print(f"❌ 查询世界状态数据失败: {e}")
    
    conn.close()

def check_novel_config_locations():
    """检查小说配置中的位置信息"""
    print("\n=== 检查小说配置中的位置信息 ===")
    
    conn = sqlite3.connect('novel_database.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute('SELECT id, title, config FROM novels WHERE config IS NOT NULL')
        novels = cursor.fetchall()
        
        for novel_id, title, config_str in novels:
            try:
                config = json.loads(config_str)
                novel_config = config.get('novel_config', {})
                world_building = novel_config.get('world_building', {})
                
                print(f"\n小说 {novel_id}: {title}")
                
                # 检查world_map字段
                world_map = world_building.get('world_map', [])
                if world_map:
                    print(f"  📍 world_map: {world_map}")
                
                # 检查location字段
                location = world_building.get('location', '')
                if location:
                    print(f"  🏛️ location: {location}")
                
                # 检查setting字段
                setting = world_building.get('setting', '')
                if setting:
                    print(f"  🌍 setting: {setting}")
                
                if not world_map and not location and not setting:
                    print(f"  ❌ 没有位置相关信息")
                    
            except Exception as e:
                print(f"  ❌ 解析配置失败: {e}")
                
    except Exception as e:
        print(f"❌ 查询小说配置失败: {e}")
    
    conn.close()

def test_data_provider_directly():
    """直接测试数据提供者"""
    print("\n=== 直接测试数据提供者 ===")
    
    try:
        import sys
        import os
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        
        from app.core.visualization.data_providers import WorldMapDataProvider
        
        # 测试小说23
        novel_id = 23
        print(f"测试小说 {novel_id} 的数据提供者:")
        
        provider = WorldMapDataProvider(novel_id)
        data = provider.get_data(include_paths=True, include_regions=True)
        
        if 'error' in data:
            print(f"  ❌ 数据获取失败: {data['error']}")
            return False
        
        locations = data.get('locations', [])
        paths = data.get('paths', [])
        regions = data.get('regions', [])
        world_properties = data.get('world_properties', {})
        
        print(f"  ✅ 数据获取成功:")
        print(f"    - 位置数量: {len(locations)}")
        print(f"    - 路径数量: {len(paths)}")
        print(f"    - 区域数量: {len(regions)}")
        print(f"    - 世界名称: {world_properties.get('name', '未知')}")
        
        # 显示位置详情
        if locations:
            print(f"  📍 位置详情:")
            for loc in locations[:3]:  # 只显示前3个
                print(f"    - {loc.get('name', '未知')}: ({loc.get('x', 0)}, {loc.get('y', 0)})")
        
        return len(locations) > 0
        
    except Exception as e:
        print(f"  ❌ 直接测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("开始测试世界地图可视化修复效果...")
    
    # 检查数据
    check_location_data()
    check_novel_config_locations()
    
    # 直接测试数据提供者
    provider_works = test_data_provider_directly()
    
    # 测试API
    api_works = test_world_map_api()
    
    print(f"\n=== 测试总结 ===")
    
    if provider_works:
        print("✅ 数据提供者修复成功")
        print("✅ 能够从小说配置生成位置数据")
    else:
        print("❌ 数据提供者仍有问题")
    
    if api_works:
        print("✅ 世界地图可视化API修复成功")
        print("✅ 能够生成世界地图图片")
    else:
        print("❌ 世界地图可视化API仍有问题")
    
    print(f"\n🎯 修复状态:")
    if provider_works and api_works:
        print("🎉 世界地图可视化问题已完全修复！")
        print("🗺️ 现在可以生成世界地图可视化")
    elif provider_works:
        print("⚠️ 数据提供者已修复，但API仍有问题")
    else:
        print("⚠️ 还有问题需要解决")
    
    print(f"\n📖 使用说明:")
    print("1. 访问: http://localhost:3000 进入小说工作台")
    print("2. 选择一个小说，进入可视化页面")
    print("3. 点击'世界地图'可视化选项")
    print("4. 查看生成的世界地图")

if __name__ == "__main__":
    main()
