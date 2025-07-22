"""
分析世界地图数据源问题
"""

import sqlite3
import json

def analyze_data_sources():
    """分析各种数据源的情况"""
    print("=== 世界地图数据源分析 ===")
    
    conn = sqlite3.connect('novel_database.db')
    cursor = conn.cursor()
    
    # 1. 检查locations表
    print("\n1. 检查locations表:")
    try:
        cursor.execute('SELECT COUNT(*) FROM locations')
        total_locations = cursor.fetchone()[0]
        print(f"   总位置数: {total_locations}")
        
        cursor.execute('SELECT novel_id, COUNT(*) FROM locations GROUP BY novel_id')
        location_by_novel = cursor.fetchall()
        print(f"   按小说分布:")
        for novel_id, count in location_by_novel:
            cursor.execute('SELECT title FROM novels WHERE id = ?', (novel_id,))
            title = cursor.fetchone()
            title = title[0] if title else '未知'
            print(f"     小说 {novel_id} ({title}): {count} 个位置")
            
        # 查看具体的位置数据
        cursor.execute('SELECT * FROM locations LIMIT 5')
        sample_locations = cursor.fetchall()
        print(f"   示例位置数据:")
        for loc in sample_locations:
            print(f"     {loc}")
            
    except Exception as e:
        print(f"   ❌ 查询locations表失败: {e}")
    
    # 2. 检查world_states表
    print("\n2. 检查world_states表:")
    try:
        cursor.execute('SELECT COUNT(*) FROM world_states')
        total_states = cursor.fetchone()[0]
        print(f"   总世界状态数: {total_states}")
        
        if total_states > 0:
            cursor.execute('SELECT novel_id, COUNT(*) FROM world_states GROUP BY novel_id')
            states_by_novel = cursor.fetchall()
            print(f"   按小说分布:")
            for novel_id, count in states_by_novel:
                cursor.execute('SELECT title FROM novels WHERE id = ?', (novel_id,))
                title = cursor.fetchone()
                title = title[0] if title else '未知'
                print(f"     小说 {novel_id} ({title}): {count} 个世界状态")
                
            # 查看具体的世界状态数据
            cursor.execute('SELECT * FROM world_states LIMIT 3')
            sample_states = cursor.fetchall()
            print(f"   示例世界状态数据:")
            for state in sample_states:
                print(f"     ID: {state[0]}, Novel: {state[1]}, Name: {state[2]}")
        else:
            print("   ❌ 没有世界状态数据")
            
    except Exception as e:
        print(f"   ❌ 查询world_states表失败: {e}")
    
    # 3. 检查novel.config中的world_building数据
    print("\n3. 检查novel.config中的world_building数据:")
    try:
        cursor.execute('SELECT id, title, config FROM novels WHERE config IS NOT NULL')
        novels_with_config = cursor.fetchall()
        
        world_building_stats = {
            'has_world_map': 0,
            'has_location': 0,
            'has_setting': 0,
            'has_time_period': 0,
            'has_power_system': 0,
            'total_novels': len(novels_with_config)
        }
        
        detailed_analysis = []
        
        for novel_id, title, config_str in novels_with_config:
            try:
                config = json.loads(config_str)
                novel_config = config.get('novel_config', {})
                world_building = novel_config.get('world_building', {})
                
                analysis = {
                    'novel_id': novel_id,
                    'title': title,
                    'world_map': world_building.get('world_map', []),
                    'location': world_building.get('location', ''),
                    'setting': world_building.get('setting', ''),
                    'time_period': world_building.get('time_period', ''),
                    'power_system': world_building.get('power_system', {}),
                    'era_setting': world_building.get('era_setting', ''),
                    'social_structure': world_building.get('social_structure', ''),
                    'special_rules': world_building.get('special_rules', [])
                }
                
                # 统计
                if analysis['world_map']:
                    world_building_stats['has_world_map'] += 1
                if analysis['location']:
                    world_building_stats['has_location'] += 1
                if analysis['setting']:
                    world_building_stats['has_setting'] += 1
                if analysis['time_period']:
                    world_building_stats['has_time_period'] += 1
                if analysis['power_system']:
                    world_building_stats['has_power_system'] += 1
                
                detailed_analysis.append(analysis)
                
            except Exception as e:
                print(f"     解析小说 {novel_id} 配置失败: {e}")
        
        print(f"   统计结果 (总计 {world_building_stats['total_novels']} 个小说):")
        print(f"     有world_map字段: {world_building_stats['has_world_map']} 个")
        print(f"     有location字段: {world_building_stats['has_location']} 个")
        print(f"     有setting字段: {world_building_stats['has_setting']} 个")
        print(f"     有time_period字段: {world_building_stats['has_time_period']} 个")
        print(f"     有power_system字段: {world_building_stats['has_power_system']} 个")
        
        # 显示详细分析
        print(f"\n   详细分析:")
        for analysis in detailed_analysis[:5]:  # 只显示前5个
            print(f"     小说 {analysis['novel_id']}: {analysis['title']}")
            print(f"       world_map: {analysis['world_map']}")
            print(f"       location: {analysis['location']}")
            print(f"       setting: {analysis['setting'][:50]}..." if len(analysis['setting']) > 50 else f"       setting: {analysis['setting']}")
            
    except Exception as e:
        print(f"   ❌ 分析novel.config失败: {e}")
    
    conn.close()

def analyze_data_flow():
    """分析数据流向"""
    print("\n=== 数据流向分析 ===")
    
    print("当前数据获取流程:")
    print("1. 🔍 查询数据库locations表")
    print("   └─ 如果有数据 → 使用数据库位置数据")
    print("   └─ 如果没有数据 ↓")
    print("2. 🔍 查询novel.config.novel_config.world_building")
    print("   ├─ 提取world_map字段 (数组)")
    print("   ├─ 提取location字段 (字符串)")
    print("   └─ 提取setting字段 (作为region)")
    print("3. 🔍 如果还是没有数据")
    print("   └─ 生成默认位置数据 (主城、森林、山脉)")
    print("4. 🔍 查询world_states表")
    print("   └─ 获取世界属性信息")

def identify_problems():
    """识别问题"""
    print("\n=== 问题识别 ===")
    
    print("🔍 发现的问题:")
    print("1. 数据源分散:")
    print("   - locations表: 专门的位置数据")
    print("   - world_states表: 世界状态数据")
    print("   - novel.config: 小说配置数据")
    print("   - 三个数据源没有统一管理")
    
    print("\n2. 数据不一致:")
    print("   - locations表可能是手动创建的测试数据")
    print("   - novel.config是AI生成的配置数据")
    print("   - world_states表基本为空")
    print("   - 三者之间没有同步机制")
    
    print("\n3. 数据生成时机不明确:")
    print("   - 不清楚何时应该创建locations记录")
    print("   - 不清楚何时应该创建world_states记录")
    print("   - AI生成的配置没有自动转换为数据库记录")

def suggest_solutions():
    """建议解决方案"""
    print("\n=== 解决方案建议 ===")
    
    print("🎯 统一数据源方案:")
    print("1. 以novel.config为主数据源:")
    print("   - AI生成的配置是最权威的数据")
    print("   - 包含完整的世界观设定")
    print("   - 可以自动提取位置信息")
    
    print("\n2. 自动同步到数据库:")
    print("   - 当novel.config更新时，自动同步到locations表")
    print("   - 当novel.config更新时，自动同步到world_states表")
    print("   - 保持数据一致性")
    
    print("\n3. 数据获取优先级:")
    print("   - 优先使用novel.config数据 (最新、最准确)")
    print("   - 后备使用数据库数据 (可能过时)")
    print("   - 最后使用默认数据 (保证可用性)")
    
    print("\n4. 具体实现:")
    print("   - 创建统一的WorldDataService")
    print("   - 实现配置到数据库的自动同步")
    print("   - 优化数据获取逻辑")

if __name__ == "__main__":
    analyze_data_sources()
    analyze_data_flow()
    identify_problems()
    suggest_solutions()
