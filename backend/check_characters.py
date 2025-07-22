"""
检查有角色数据的小说
"""

import sqlite3
import json

def check_character_data():
    """检查角色数据"""
    print("=== 检查角色数据 ===")
    
    conn = sqlite3.connect('novel_database.db')
    cursor = conn.cursor()
    
    # 查找有角色数据的小说
    cursor.execute('''
        SELECT DISTINCT novel_id, COUNT(*) as character_count
        FROM agent_data 
        WHERE agent_type = 'character' AND data_type = 'character_profile'
        GROUP BY novel_id
        ORDER BY character_count DESC
    ''')
    
    results = cursor.fetchall()
    print(f'找到 {len(results)} 个有角色数据的小说:')
    
    for novel_id, count in results:
        cursor.execute('SELECT title FROM novels WHERE id = ?', (novel_id,))
        title_result = cursor.fetchone()
        title = title_result[0] if title_result else '未知'
        print(f'  小说 {novel_id}: {title} - {count} 个角色')
        
        # 获取角色详情
        cursor.execute('''
            SELECT data_key, content 
            FROM agent_data 
            WHERE novel_id = ? AND agent_type = 'character' AND data_type = 'character_profile'
        ''', (novel_id,))
        
        characters = cursor.fetchall()
        for data_key, content_str in characters:
            try:
                content = json.loads(content_str)
                name = content.get('name', data_key)
                role = content.get('role', '未知')
                print(f'    - {name} ({role})')
            except:
                print(f'    - {data_key} (解析失败)')
    
    conn.close()
    return results

def test_visualization_with_valid_novel():
    """使用有角色数据的小说测试可视化"""
    print("\n=== 测试可视化API ===")
    
    import requests
    
    # 获取有角色数据的小说
    results = check_character_data()
    
    if not results:
        print("❌ 没有找到有角色数据的小说")
        return
    
    # 使用第一个有角色数据的小说
    novel_id = results[0][0]
    print(f"\n使用小说 {novel_id} 测试可视化...")
    
    base_url = "http://127.0.0.1:4649/api/v1"
    url = f"{base_url}/visualizations/{novel_id}/character_relationships"
    
    request_data = {
        "options": {
            "output_format": "png",
            "width": 800,
            "height": 600,
            "dpi": 100
        }
    }
    
    try:
        response = requests.post(url, json=request_data, timeout=30)
        
        print(f"响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ 可视化生成成功!")
            print(f"结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
        else:
            print(f"❌ 可视化生成失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            
    except Exception as e:
        print(f"❌ 请求失败: {e}")

if __name__ == "__main__":
    test_visualization_with_valid_novel()
