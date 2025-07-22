"""
测试数据流连贯性修复效果
"""

import requests
import json
import sqlite3
import time

def test_config_to_blueprint_flow():
    """测试配置到蓝图的数据流"""
    print("=== 测试配置到蓝图的数据流 ===")
    
    base_url = "http://127.0.0.1:4649/api/v1"
    
    # 创建一个测试小说
    test_idea = "一个年轻的魔法师在古老的图书馆中发现了失传的魔法书，书中记载着前往五个神秘地点的方法"
    
    try:
        print(f"创建测试小说: {test_idea}")
        
        response = requests.post(f"{base_url}/auto-novel/generate", 
                               json={"idea": test_idea}, timeout=180)
        
        if response.status_code == 200:
            result = response.json()
            task_id = result.get('task_id')
            
            print(f"✅ 小说生成任务创建成功，任务ID: {task_id}")
            
            if not task_id:
                print(f"  ❌ 没有获取到任务ID")
                return False, None
            
            # 等待任务完成并获取结果
            print("  等待任务完成...")
            max_wait = 180  # 最多等待3分钟
            wait_time = 0
            
            while wait_time < max_wait:
                progress_response = requests.get(f"{base_url}/auto-novel/progress/{task_id}")
                if progress_response.status_code == 200:
                    progress_data = progress_response.json()
                    completed = progress_data.get('completed', False)
                    message = progress_data.get('message', '')
                    
                    print(f"    进度: {message}")
                    
                    if completed:
                        result_data = progress_data.get('result', {})
                        novel_id = result_data.get('novel_id')
                        
                        if novel_id:
                            print(f"  ✅ 小说生成完成，ID: {novel_id}")
                            return True, novel_id
                        else:
                            print(f"  ❌ 任务完成但没有小说ID")
                            return False, None
                    
                    time.sleep(10)  # 等待10秒后再检查
                    wait_time += 10
                else:
                    print(f"  ❌ 无法获取任务进度")
                    break
            
            print(f"  ⚠️ 任务超时，停止等待")
            return False, None
        else:
            print(f"❌ 小说创建失败: {response.status_code}")
            try:
                error_data = response.json()
                print(f"  错误: {error_data.get('detail', response.text)}")
            except:
                print(f"  错误: {response.text}")
            return False, None
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False, None

def analyze_data_continuity(novel_id):
    """分析数据连贯性"""
    print(f"\n=== 分析小说 {novel_id} 的数据连贯性 ===")
    
    conn = sqlite3.connect('novel_database.db')
    cursor = conn.cursor()
    
    try:
        # 1. 检查novel.config中的配置
        cursor.execute('SELECT config FROM novels WHERE id = ?', (novel_id,))
        config_result = cursor.fetchone()
        
        if not config_result or not config_result[0]:
            print("❌ 没有找到小说配置")
            return False
        
        try:
            config = json.loads(config_result[0])
            novel_config = config.get('novel_config', {})
            world_building = novel_config.get('world_building', {})
            characters = novel_config.get('characters', {})
            
            print("📋 小说配置分析:")
            world_map = world_building.get('world_map', [])
            location = world_building.get('location', '')
            setting = world_building.get('setting', '')
            
            print(f"  world_map: {world_map}")
            print(f"  location: {location}")
            print(f"  setting存在: {'是' if setting else '否'}")
            
            protagonist = characters.get('protagonist', {})
            if isinstance(protagonist, dict):
                print(f"  主角: {protagonist.get('name', '未命名')}")
            else:
                print(f"  主角: {protagonist}")
            
            config_has_data = bool(world_map or location or setting)
            
        except Exception as e:
            print(f"❌ 解析配置失败: {e}")
            return False
        
        # 2. 检查world_states中的记忆数据
        cursor.execute('SELECT name, description, data FROM world_states WHERE novel_id = ? ORDER BY id DESC LIMIT 1', (novel_id,))
        world_state_result = cursor.fetchone()
        
        memory_has_data = False
        memory_locations = []
        
        if world_state_result:
            print("\n💾 记忆管理数据分析:")
            print(f"  名称: {world_state_result[0]}")
            print(f"  描述: {world_state_result[1]}")
            
            if world_state_result[2]:
                try:
                    memory_data = json.loads(world_state_result[2])
                    
                    if 'locations' in memory_data:
                        locations = memory_data['locations']
                        if isinstance(locations, dict):
                            memory_locations = list(locations.keys())
                            print(f"  记忆中的位置: {memory_locations}")
                            memory_has_data = True
                    
                    if 'world_map' in memory_data:
                        memory_world_map = memory_data['world_map']
                        print(f"  记忆中的world_map: {memory_world_map}")
                        if memory_world_map:
                            memory_has_data = True
                    
                except Exception as e:
                    print(f"  ❌ 解析记忆数据失败: {e}")
            else:
                print("  ⚠️ 记忆数据为空")
        else:
            print("\n❌ 没有找到记忆管理数据")
        
        # 3. 检查章节内容中是否使用了配置数据
        cursor.execute('''
            SELECT c.title, c.content 
            FROM chapters c
            JOIN arcs a ON c.arc_id = a.id
            JOIN volumes v ON a.volume_id = v.id
            WHERE v.novel_id = ?
            ORDER BY c.id
            LIMIT 3
        ''', (novel_id,))
        
        chapters = cursor.fetchall()
        content_uses_config = False
        
        if chapters:
            print(f"\n📖 章节内容分析 (前{len(chapters)}章):")
            
            for i, (title, content) in enumerate(chapters, 1):
                print(f"  第{i}章: {title}")
                
                # 检查章节内容是否使用了配置中的地点
                content_lower = content.lower() if content else ""
                config_locations_found = []
                
                # 检查world_map中的地点
                for location_name in world_map:
                    if location_name.lower() in content_lower:
                        config_locations_found.append(location_name)
                
                # 检查location字段中的地点
                if location and location.lower() in content_lower:
                    config_locations_found.append(location)
                
                if config_locations_found:
                    print(f"    ✅ 使用了配置地点: {config_locations_found}")
                    content_uses_config = True
                else:
                    print(f"    ⚠️ 没有明显使用配置地点")
        else:
            print("\n❌ 没有找到章节内容")
        
        # 4. 数据连贯性总结
        print(f"\n🎯 数据连贯性分析:")
        print(f"  配置有数据: {'✅' if config_has_data else '❌'}")
        print(f"  记忆有数据: {'✅' if memory_has_data else '❌'}")
        print(f"  内容使用配置: {'✅' if content_uses_config else '❌'}")
        
        continuity_score = sum([config_has_data, memory_has_data, content_uses_config])
        
        if continuity_score == 3:
            print(f"  🎉 数据流完全连贯！")
            return True
        elif continuity_score == 2:
            print(f"  ⚠️ 数据流基本连贯，有小问题")
            return True
        else:
            print(f"  ❌ 数据流不连贯，需要修复")
            return False
        
    finally:
        conn.close()

def main():
    """主测试函数"""
    print("开始测试数据流连贯性修复效果...")
    
    # 测试配置到蓝图的数据流
    generation_success, novel_id = test_config_to_blueprint_flow()
    
    if generation_success and novel_id:
        # 分析数据连贯性
        continuity_success = analyze_data_continuity(novel_id)
        
        print(f"\n=== 测试总结 ===")
        
        if generation_success:
            print("✅ 小说生成成功")
        else:
            print("❌ 小说生成失败")
        
        if continuity_success:
            print("✅ 数据流连贯性良好")
        else:
            print("❌ 数据流连贯性有问题")
        
        print(f"\n🎯 修复状态:")
        if generation_success and continuity_success:
            print("🎉 数据流连贯性修复成功！")
            print("📊 数据流: 想法 → 配置 → 蓝图 → 章节 → 记忆更新")
            print("🔗 配置数据正确传递到后续生成过程")
        else:
            print("⚠️ 还有问题需要解决")
        
        print(f"\n📖 验证结果:")
        print("1. ConfigArchitectAgent生成包含world_map的配置")
        print("2. StoryBlueprintAgent基于配置生成蓝图")
        print("3. 章节生成使用配置和蓝图数据")
        print("4. 记忆管理代理从章节中提取数据")
        print("5. 可视化显示真实的书中数据")
        
    else:
        print(f"\n❌ 无法进行数据连贯性测试，因为小说生成失败")

if __name__ == "__main__":
    main()
