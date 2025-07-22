import sqlite3
import json

# 连接数据库
conn = sqlite3.connect('novel_database.db')
cursor = conn.cursor()

# 获取小说配置
cursor.execute('SELECT id, title, config FROM novels ORDER BY id')
novels = cursor.fetchall()

print("=== 小说配置检查 ===")
for novel_id, title, config_str in novels:
    print(f"\n小说 {novel_id}: {title}")
    if config_str:
        try:
            config = json.loads(config_str)
            print("配置结构:")
            print(json.dumps(config, indent=2, ensure_ascii=False))
            
            # 检查novel_config字段
            if 'novel_config' in config:
                novel_config = config['novel_config']
                print("\nnovel_config字段存在:")
                if 'characters' in novel_config:
                    print("- characters字段存在")
                    characters = novel_config['characters']
                    if 'protagonist' in characters:
                        print(f"  - 主角: {characters['protagonist'].get('name', '未知')}")
                else:
                    print("- characters字段不存在")
            else:
                print("novel_config字段不存在")
        except Exception as e:
            print(f"解析配置失败: {e}")
    else:
        print("无配置数据")

# 检查智能体数据
print("\n=== 智能体数据检查 ===")
cursor.execute('SELECT novel_id, agent_type, data_type, data_key, content FROM agent_data ORDER BY novel_id, agent_type')
agent_data = cursor.fetchall()

for novel_id, agent_type, data_type, data_key, content_str in agent_data:
    print(f"\n小说 {novel_id} - {agent_type}.{data_type}")
    if data_key:
        print(f"  数据键: {data_key}")
    try:
        content = json.loads(content_str)
        if agent_type == 'config_architect' and data_type == 'novel_config':
            print("  ConfigArchitectAgent数据:")
            if 'novel_config' in content and 'characters' in content['novel_config']:
                characters = content['novel_config']['characters']
                if 'protagonist' in characters:
                    print(f"    主角: {characters['protagonist'].get('name', '未知')}")
        elif agent_type == 'character' and data_type == 'character_profile':
            print(f"  CharacterAgent数据: {data_key}")
            print(f"    内容: {content}")
    except Exception as e:
        print(f"  解析内容失败: {e}")

conn.close()
