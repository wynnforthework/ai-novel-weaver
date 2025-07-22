"""
简单测试数据流修复效果
"""

import requests
import json
import sqlite3

def test_existing_novels_world_map():
    """测试现有小说的world_map数据"""
    print("=== 测试现有小说的world_map数据 ===")
    
    conn = sqlite3.connect('novel_database.db')
    cursor = conn.cursor()
    
    try:
        # 获取有配置的小说
        cursor.execute('SELECT id, title, config FROM novels WHERE config IS NOT NULL LIMIT 5')
        novels = cursor.fetchall()
        
        world_map_count = 0
        location_count = 0
        
        for novel_id, title, config_str in novels:
            print(f"\n小说 {novel_id}: {title}")
            
            try:
                config = json.loads(config_str)
                novel_config = config.get('novel_config', {})
                world_building = novel_config.get('world_building', {})
                
                world_map = world_building.get('world_map', [])
                location = world_building.get('location', '')
                setting = world_building.get('setting', '')
                
                print(f"  world_map: {world_map}")
                print(f"  location: {location}")
                print(f"  setting存在: {'是' if setting else '否'}")
                
                if world_map:
                    world_map_count += 1
                if location:
                    location_count += 1
                    
            except Exception as e:
                print(f"  ❌ 解析配置失败: {e}")
        
        print(f"\n统计结果:")
        print(f"  有world_map的小说: {world_map_count}/{len(novels)}")
        print(f"  有location的小说: {location_count}/{len(novels)}")
        
        return world_map_count > 0 or location_count > 0
        
    finally:
        conn.close()

def test_world_data_service_api():
    """测试WorldDataService通过可视化API"""
    print("\n=== 测试WorldDataService（通过可视化API） ===")
    
    base_url = "http://127.0.0.1:4649/api/v1"
    
    # 测试几个现有小说
    test_novels = [1, 12, 13, 18, 23]
    
    success_count = 0
    memory_data_count = 0
    config_data_count = 0
    
    for novel_id in test_novels:
        print(f"\n测试小说 {novel_id}:")
        
        try:
            request_data = {
                "options": {
                    "output_format": "png",
                    "width": 800,
                    "height": 600,
                    "dpi": 100
                }
            }
            
            response = requests.post(f"{base_url}/visualizations/{novel_id}/world_map", 
                                   json=request_data, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                title = result.get('title', '')
                description = result.get('description', '')
                
                print(f"  ✅ 可视化成功")
                print(f"  标题: {title}")
                print(f"  描述: {description[:100]}..." if len(description) > 100 else f"  描述: {description}")
                
                success_count += 1
                
                # 分析数据来源
                if 'memory' in description.lower():
                    memory_data_count += 1
                    print(f"  🎯 使用记忆管理数据")
                elif 'config' in description.lower() or '配置' in description:
                    config_data_count += 1
                    print(f"  📋 使用配置数据")
                else:
                    print(f"  ❓ 数据来源不明")
                    
            else:
                print(f"  ❌ 可视化失败: {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"  错误: {error_data.get('detail', response.text)}")
                except:
                    print(f"  错误: {response.text}")
                    
        except Exception as e:
            print(f"  ❌ 请求异常: {e}")
    
    print(f"\n可视化测试结果:")
    print(f"  成功率: {success_count}/{len(test_novels)} ({success_count/len(test_novels)*100:.1f}%)")
    print(f"  使用记忆数据: {memory_data_count} 个")
    print(f"  使用配置数据: {config_data_count} 个")
    
    return success_count > 0

def check_memory_management_status():
    """检查记忆管理状态"""
    print("\n=== 检查记忆管理状态 ===")
    
    conn = sqlite3.connect('novel_database.db')
    cursor = conn.cursor()
    
    try:
        # 检查world_states表
        cursor.execute('SELECT COUNT(*) FROM world_states')
        total_states = cursor.fetchone()[0]
        print(f"world_states表总记录数: {total_states}")
        
        if total_states > 0:
            cursor.execute('SELECT novel_id, COUNT(*) FROM world_states GROUP BY novel_id')
            states_by_novel = cursor.fetchall()
            print(f"按小说分布:")
            for novel_id, count in states_by_novel:
                cursor.execute('SELECT title FROM novels WHERE id = ?', (novel_id,))
                title = cursor.fetchone()
                title = title[0] if title else '未知'
                print(f"  小说 {novel_id} ({title}): {count} 个状态")
            
            # 检查最新的几个状态
            cursor.execute('SELECT novel_id, name, description, data FROM world_states ORDER BY id DESC LIMIT 3')
            recent_states = cursor.fetchall()
            print(f"\n最新的世界状态:")
            for novel_id, name, description, data in recent_states:
                print(f"  小说 {novel_id}: {name}")
                print(f"    描述: {description}")
                if data:
                    try:
                        data_obj = json.loads(data)
                        if 'locations' in data_obj:
                            locations = data_obj['locations']
                            print(f"    位置数据: {len(locations) if isinstance(locations, dict) else 'N/A'} 个位置")
                        if 'world_map' in data_obj:
                            world_map = data_obj['world_map']
                            print(f"    world_map: {world_map}")
                    except:
                        print(f"    数据解析失败")
                else:
                    print(f"    无数据")
            
            return True
        else:
            print(f"❌ world_states表为空，记忆管理可能没有工作")
            return False
            
    except Exception as e:
        print(f"❌ 检查记忆管理状态失败: {e}")
        return False
    finally:
        conn.close()

def analyze_data_flow_issues():
    """分析数据流问题"""
    print("\n=== 数据流问题分析 ===")
    
    print("当前数据流应该是:")
    print("1. 用户想法 → ConfigArchitectAgent → novel_config (包含world_map)")
    print("2. novel_config → 章节生成 → 记忆管理代理更新 → world_states表")
    print("3. 可视化 → WorldDataService → 优先从world_states获取数据")
    
    print("\n可能的问题:")
    print("1. ConfigArchitectAgent没有生成world_map数据")
    print("2. 记忆管理代理没有被正确调用")
    print("3. 记忆管理代理没有正确更新world_states表")
    print("4. WorldDataService没有正确从world_states获取数据")
    
    print("\n建议的修复顺序:")
    print("1. 首先确保ConfigArchitectAgent生成world_map")
    print("2. 然后确保记忆管理代理在章节生成后被调用")
    print("3. 最后确保可视化从正确的数据源获取数据")

def main():
    """主测试函数"""
    print("开始简单测试数据流修复效果...")
    
    # 测试现有数据
    existing_data_ok = test_existing_novels_world_map()
    
    # 测试可视化API
    visualization_ok = test_world_data_service_api()
    
    # 检查记忆管理
    memory_ok = check_memory_management_status()
    
    # 分析问题
    analyze_data_flow_issues()
    
    print(f"\n=== 简单测试总结 ===")
    
    if existing_data_ok:
        print("✅ 现有小说有world_map或location数据")
    else:
        print("❌ 现有小说缺少world_map和location数据")
    
    if visualization_ok:
        print("✅ 可视化API正常工作")
    else:
        print("❌ 可视化API有问题")
    
    if memory_ok:
        print("✅ 记忆管理有数据")
    else:
        print("❌ 记忆管理没有数据")
    
    print(f"\n🎯 当前状态:")
    if existing_data_ok and visualization_ok:
        if memory_ok:
            print("🎉 基本数据流正常，可能只需要微调")
        else:
            print("⚠️ 配置和可视化正常，但记忆管理需要修复")
    else:
        print("⚠️ 基础数据或可视化有问题，需要重点修复")

if __name__ == "__main__":
    main()
