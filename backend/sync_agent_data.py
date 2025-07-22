"""
同步现有小说的智能体数据
为没有智能体数据的小说补充数据
"""

import sqlite3
import json
from datetime import datetime

def sync_config_architect_data():
    """同步ConfigArchitectAgent数据"""
    print("=== 同步ConfigArchitectAgent数据 ===")
    
    conn = sqlite3.connect('novel_database.db')
    cursor = conn.cursor()
    
    # 获取有novel_config但没有智能体数据的小说
    cursor.execute('''
        SELECT n.id, n.title, n.config
        FROM novels n
        WHERE n.config LIKE '%novel_config%'
        AND n.id NOT IN (
            SELECT DISTINCT novel_id 
            FROM agent_data 
            WHERE agent_type = 'config_architect' 
            AND data_type = 'novel_config'
        )
    ''')
    
    novels = cursor.fetchall()
    
    print(f"找到 {len(novels)} 个需要同步的小说")
    
    for novel_id, title, config_str in novels:
        print(f"同步小说 {novel_id}: {title}")
        
        try:
            config = json.loads(config_str)
            if 'novel_config' in config:
                # 创建智能体数据记录
                agent_data = {
                    'novel_config': config['novel_config']
                }
                
                cursor.execute('''
                    INSERT INTO agent_data 
                    (novel_id, agent_type, data_type, content, version, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    novel_id,
                    'config_architect',
                    'novel_config',
                    json.dumps(agent_data, ensure_ascii=False),
                    1,
                    datetime.utcnow().isoformat(),
                    datetime.utcnow().isoformat()
                ))
                
                print(f"  ✅ 已同步ConfigArchitectAgent数据")
                
        except Exception as e:
            print(f"  ❌ 同步失败: {e}")
    
    conn.commit()
    conn.close()

def sync_character_data():
    """同步角色数据"""
    print("\n=== 同步角色数据 ===")
    
    conn = sqlite3.connect('novel_database.db')
    cursor = conn.cursor()
    
    # 获取有角色配置但没有智能体角色数据的小说
    cursor.execute('''
        SELECT n.id, n.title, n.config
        FROM novels n
        WHERE n.config LIKE '%protagonist%'
        AND n.id NOT IN (
            SELECT DISTINCT novel_id 
            FROM agent_data 
            WHERE agent_type = 'character' 
            AND data_type = 'character_profile'
        )
    ''')
    
    novels = cursor.fetchall()
    
    print(f"找到 {len(novels)} 个需要同步角色数据的小说")
    
    for novel_id, title, config_str in novels:
        print(f"同步小说 {novel_id}: {title}")
        
        try:
            config = json.loads(config_str)
            novel_config = config.get('novel_config', {})
            characters = novel_config.get('characters', {})
            
            # 同步主角数据
            if 'protagonist' in characters:
                protagonist = characters['protagonist']
                character_name = protagonist.get('name', '主角')
                
                character_data = {
                    'name': character_name,
                    'role': 'protagonist',
                    'description': protagonist.get('description', ''),
                    'personality_traits': protagonist.get('personality_traits', []),
                    'motivation': protagonist.get('motivation', ''),
                    'growth_arc': protagonist.get('growth_arc', ''),
                    'special_ability': protagonist.get('special_ability', '')
                }
                
                cursor.execute('''
                    INSERT INTO agent_data 
                    (novel_id, agent_type, data_type, data_key, content, version, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    novel_id,
                    'character',
                    'character_profile',
                    character_name,
                    json.dumps(character_data, ensure_ascii=False),
                    1,
                    datetime.utcnow().isoformat(),
                    datetime.utcnow().isoformat()
                ))
                
                print(f"  ✅ 已同步主角数据: {character_name}")
            
            # 同步反派数据
            if 'antagonists' in characters and isinstance(characters['antagonists'], list):
                for i, antagonist in enumerate(characters['antagonists']):
                    antagonist_name = antagonist.get('name', f'反派{i+1}')
                    
                    character_data = {
                        'name': antagonist_name,
                        'role': 'antagonist',
                        'description': antagonist.get('description', ''),
                        'antagonist_type': antagonist.get('antagonist_type', ''),
                        'conflict_point': antagonist.get('conflict_point', '')
                    }
                    
                    cursor.execute('''
                        INSERT INTO agent_data 
                        (novel_id, agent_type, data_type, data_key, content, version, created_at, updated_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        novel_id,
                        'character',
                        'character_profile',
                        antagonist_name,
                        json.dumps(character_data, ensure_ascii=False),
                        1,
                        datetime.utcnow().isoformat(),
                        datetime.utcnow().isoformat()
                    ))
                    
                    print(f"  ✅ 已同步反派数据: {antagonist_name}")
            
            # 同步配角数据
            if 'supporting_characters' in characters and isinstance(characters['supporting_characters'], list):
                for i, supporting in enumerate(characters['supporting_characters']):
                    supporting_name = supporting.get('name', f'配角{i+1}')
                    
                    character_data = {
                        'name': supporting_name,
                        'role': 'supporting',
                        'description': supporting.get('description', ''),
                        'character_role': supporting.get('role', ''),
                        'relation_to_protagonist': supporting.get('relation_to_protagonist', '')
                    }
                    
                    cursor.execute('''
                        INSERT INTO agent_data 
                        (novel_id, agent_type, data_type, data_key, content, version, created_at, updated_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        novel_id,
                        'character',
                        'character_profile',
                        supporting_name,
                        json.dumps(character_data, ensure_ascii=False),
                        1,
                        datetime.utcnow().isoformat(),
                        datetime.utcnow().isoformat()
                    ))
                    
                    print(f"  ✅ 已同步配角数据: {supporting_name}")
                
        except Exception as e:
            print(f"  ❌ 同步失败: {e}")
    
    conn.commit()
    conn.close()

def create_sample_sessions():
    """为同步的数据创建示例会话记录"""
    print("\n=== 创建示例会话记录 ===")
    
    conn = sqlite3.connect('novel_database.db')
    cursor = conn.cursor()
    
    # 为有智能体数据但没有会话记录的小说创建会话
    cursor.execute('''
        SELECT DISTINCT ad.novel_id, n.title
        FROM agent_data ad
        JOIN novels n ON ad.novel_id = n.id
        WHERE ad.novel_id NOT IN (
            SELECT DISTINCT novel_id FROM agent_sessions
        )
        LIMIT 5
    ''')
    
    novels = cursor.fetchall()
    
    for novel_id, title in novels:
        print(f"为小说 {novel_id}: {title} 创建会话记录")
        
        # 创建配置会话
        cursor.execute('''
            INSERT INTO agent_sessions 
            (novel_id, session_type, agent_type, status, input_data, output_data, execution_time, created_at, completed_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            novel_id,
            'initialization',
            'config_architect',
            'completed',
            json.dumps({'command': '数据同步生成的配置'}, ensure_ascii=False),
            json.dumps({'status': 'synced'}, ensure_ascii=False),
            1000,
            datetime.utcnow().isoformat(),
            datetime.utcnow().isoformat()
        ))
        
        print(f"  ✅ 已创建配置会话记录")
    
    conn.commit()
    conn.close()

if __name__ == "__main__":
    print("开始同步智能体数据...")
    
    sync_config_architect_data()
    sync_character_data()
    create_sample_sessions()
    
    print("\n=== 同步完成 ===")
    print("现在可以重新测试前端功能！")
