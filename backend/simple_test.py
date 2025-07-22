"""
简单测试修复效果
"""

import sqlite3
import json

def test_novel_configs():
    """测试小说配置完整性"""
    print("=== 测试小说配置完整性 ===")
    
    conn = sqlite3.connect('novel_database.db')
    cursor = conn.cursor()
    
    # 获取有novel_config的小说
    cursor.execute('SELECT id, title, config FROM novels WHERE config LIKE "%novel_config%"')
    novels = cursor.fetchall()
    
    print(f"找到 {len(novels)} 个有novel_config的小说:")
    
    for novel_id, title, config_str in novels:
        print(f"\n小说 {novel_id}: {title}")
        try:
            config = json.loads(config_str)
            novel_config = config.get('novel_config', {})
            
            # 检查必需字段
            required_fields = {
                'basic_settings': ['title', 'genre', 'theme', 'style'],
                'world_building': ['time_period', 'location', 'setting'],
                'characters': ['protagonist'],
                'plot_structure': ['main_conflict', 'resolution']
            }
            
            for section, fields in required_fields.items():
                if section in novel_config:
                    print(f"  ✅ {section}字段存在")
                    section_data = novel_config[section]
                    
                    for field in fields:
                        if field in section_data:
                            if field == 'protagonist' and 'name' in section_data[field]:
                                print(f"    ✅ 主角姓名: {section_data[field]['name']}")
                            else:
                                print(f"    ✅ {field}: 存在")
                        else:
                            print(f"    ❌ {field}: 缺失")
                else:
                    print(f"  ❌ {section}字段缺失")
                    
        except Exception as e:
            print(f"  ❌ 解析配置失败: {e}")
    
    conn.close()

def test_agent_data():
    """测试智能体数据"""
    print("\n=== 测试智能体数据 ===")
    
    conn = sqlite3.connect('novel_database.db')
    cursor = conn.cursor()
    
    # 获取智能体数据统计
    cursor.execute('''
        SELECT novel_id, agent_type, data_type, COUNT(*) as count
        FROM agent_data 
        GROUP BY novel_id, agent_type, data_type
        ORDER BY novel_id
    ''')
    
    data_stats = cursor.fetchall()
    
    if data_stats:
        print("智能体数据统计:")
        current_novel = None
        for novel_id, agent_type, data_type, count in data_stats:
            if current_novel != novel_id:
                print(f"\n小说 {novel_id}:")
                current_novel = novel_id
            print(f"  - {agent_type}.{data_type}: {count} 条记录")
    else:
        print("❌ 没有智能体数据")
    
    # 获取会话数据统计
    cursor.execute('''
        SELECT novel_id, agent_type, status, COUNT(*) as count
        FROM agent_sessions 
        GROUP BY novel_id, agent_type, status
        ORDER BY novel_id
    ''')
    
    session_stats = cursor.fetchall()
    
    if session_stats:
        print("\n会话数据统计:")
        current_novel = None
        for novel_id, agent_type, status, count in session_stats:
            if current_novel != novel_id:
                print(f"\n小说 {novel_id}:")
                current_novel = novel_id
            print(f"  - {agent_type} ({status}): {count} 个会话")
    else:
        print("❌ 没有会话数据")
    
    conn.close()

def test_character_consistency():
    """测试角色数据一致性"""
    print("\n=== 测试角色数据一致性 ===")
    
    conn = sqlite3.connect('novel_database.db')
    cursor = conn.cursor()
    
    # 获取有角色配置的小说
    cursor.execute('''
        SELECT n.id, n.title, n.config, ad.content
        FROM novels n
        LEFT JOIN agent_data ad ON n.id = ad.novel_id 
            AND ad.agent_type = 'character' 
            AND ad.data_type = 'character_profile'
        WHERE n.config LIKE '%protagonist%'
    ''')
    
    results = cursor.fetchall()
    
    for novel_id, title, config_str, agent_content_str in results:
        print(f"\n小说 {novel_id}: {title}")
        
        try:
            # 从配置获取主角名
            config = json.loads(config_str)
            protagonist = config.get('novel_config', {}).get('characters', {}).get('protagonist', {})
            config_name = protagonist.get('name', '未知')
            print(f"  配置中主角: {config_name}")
            
            # 从智能体数据获取角色名
            if agent_content_str:
                agent_content = json.loads(agent_content_str)
                agent_name = agent_content.get('name', '未知')
                print(f"  智能体角色: {agent_name}")
                
                if config_name == agent_name:
                    print("  ✅ 角色名一致")
                else:
                    print("  ❌ 角色名不一致")
            else:
                print("  ❌ 无智能体角色数据")
                
        except Exception as e:
            print(f"  ❌ 数据解析失败: {e}")
    
    conn.close()

if __name__ == "__main__":
    test_novel_configs()
    test_agent_data()
    test_character_consistency()
