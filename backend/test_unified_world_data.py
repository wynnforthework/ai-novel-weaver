"""
测试统一世界数据源的效果
"""

import requests
import json
import sqlite3

def test_world_data_service():
    """测试WorldDataService"""
    print("=== 测试WorldDataService ===")
    
    try:
        import sys
        import os
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        
        from app.services.world_data_service import WorldDataService
        from app.db.session import SessionLocal
        
        db = SessionLocal()
        try:
            world_service = WorldDataService(db)
            
            # 测试几个小说
            test_novels = [1, 12, 13, 18, 23]
            
            for novel_id in test_novels:
                print(f"\n测试小说 {novel_id}:")
                
                # 获取统一的世界数据
                world_data = world_service.get_world_data(novel_id)
                
                locations = world_data['locations']
                regions = world_data['regions']
                world_properties = world_data['world_properties']
                
                print(f"  📍 位置数量: {len(locations)}")
                print(f"  🗺️ 区域数量: {len(regions)}")
                print(f"  🌍 世界名称: {world_properties.get('name', '未知')}")
                
                # 显示位置详情
                if locations:
                    print(f"  位置详情:")
                    for loc in locations[:3]:  # 只显示前3个
                        source = loc.get('source', '未知')
                        print(f"    - {loc.get('name', '未知')} (来源: {source})")
                
                # 检查数据来源
                if locations:
                    sources = set(loc.get('source', '未知') for loc in locations)
                    print(f"  数据来源: {', '.join(sources)}")
                    
                    if 'config_world_map' in sources:
                        print(f"  ✅ 成功从novel.config.world_map获取数据")
                    elif 'config_location' in sources:
                        print(f"  ✅ 成功从novel.config.location获取数据")
                    elif 'config_parsed' in sources:
                        print(f"  ✅ 成功解析novel.config.location中的多个地点")
                    elif 'database' in sources:
                        print(f"  ⚠️ 使用数据库数据（可能是测试数据）")
                    elif 'default' in sources:
                        print(f"  ⚠️ 使用默认数据（没有找到其他数据源）")
                else:
                    print(f"  ❌ 没有位置数据")
        
        finally:
            db.close()
            
        return True
        
    except Exception as e:
        print(f"❌ 测试WorldDataService失败: {e}")
        return False

def test_world_map_visualization_with_unified_data():
    """测试使用统一数据的世界地图可视化"""
    print("\n=== 测试统一数据的世界地图可视化 ===")
    
    base_url = "http://127.0.0.1:4649/api/v1"
    
    # 测试几个小说
    test_novels = [1, 12, 13, 18, 23]
    
    success_count = 0
    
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
                print(f"  ✅ 世界地图生成成功")
                print(f"  📊 标题: {result.get('title', '未知')}")
                print(f"  📝 描述: {result.get('description', '无')}")
                success_count += 1
            else:
                print(f"  ❌ 生成失败: {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"  错误: {error_data.get('detail', response.text)}")
                except:
                    print(f"  错误: {response.text}")
                    
        except Exception as e:
            print(f"  ❌ 请求异常: {e}")
    
    print(f"\n成功率: {success_count}/{len(test_novels)} ({success_count/len(test_novels)*100:.1f}%)")
    return success_count > 0

def test_config_architect_world_map():
    """测试ConfigArchitectAgent是否生成world_map数据"""
    print("\n=== 测试ConfigArchitectAgent的world_map生成 ===")
    
    try:
        import sys
        import os
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        
        from app.core.agents.config_architect import ConfigArchitectAgent
        from app.services.llm_service import LLMService
        
        # 创建服务
        llm_service = LLMService()
        config_architect = ConfigArchitectAgent(llm_service)
        
        # 测试生成配置
        test_idea = "一个现代程序员穿越到魔法世界，用编程思维学习魔法的故事"
        
        print(f"测试想法: {test_idea}")
        print("正在生成配置...")
        
        try:
            result = config_architect.execute(test_idea, {})
            
            if 'novel_config' in result:
                novel_config = result['novel_config']
                world_building = novel_config.get('world_building', {})
                world_map = world_building.get('world_map', [])
                location = world_building.get('location', '')
                setting = world_building.get('setting', '')
                
                print(f"✅ 配置生成成功")
                print(f"  world_map: {world_map}")
                print(f"  location: {location}")
                print(f"  setting: {setting[:100]}..." if len(setting) > 100 else f"  setting: {setting}")
                
                if world_map and len(world_map) > 0:
                    print(f"  ✅ world_map字段包含 {len(world_map)} 个地点")
                    return True
                else:
                    print(f"  ❌ world_map字段为空")
                    return False
            else:
                print(f"❌ 配置生成失败：没有novel_config字段")
                return False
                
        except Exception as e:
            print(f"❌ 配置生成异常: {e}")
            return False
            
    except Exception as e:
        print(f"❌ 测试ConfigArchitectAgent失败: {e}")
        return False

def analyze_data_source_priority():
    """分析数据源优先级的效果"""
    print("\n=== 分析数据源优先级效果 ===")
    
    conn = sqlite3.connect('novel_database.db')
    cursor = conn.cursor()
    
    try:
        # 获取有配置的小说
        cursor.execute('SELECT id, title, config FROM novels WHERE config IS NOT NULL LIMIT 5')
        novels = cursor.fetchall()
        
        for novel_id, title, config_str in novels:
            print(f"\n小说 {novel_id}: {title}")
            
            try:
                config = json.loads(config_str)
                novel_config = config.get('novel_config', {})
                world_building = novel_config.get('world_building', {})
                
                # 检查配置数据
                world_map = world_building.get('world_map', [])
                location = world_building.get('location', '')
                setting = world_building.get('setting', '')
                
                print(f"  配置数据:")
                print(f"    world_map: {world_map}")
                print(f"    location: {location}")
                print(f"    setting存在: {'是' if setting else '否'}")
                
                # 检查数据库数据
                cursor.execute('SELECT COUNT(*) FROM locations WHERE novel_id = ?', (novel_id,))
                db_location_count = cursor.fetchone()[0]
                print(f"  数据库位置数: {db_location_count}")
                
                # 预测数据源优先级
                if world_map:
                    print(f"  🎯 预测使用: novel.config.world_map (优先级最高)")
                elif location:
                    print(f"  🎯 预测使用: novel.config.location (优先级中等)")
                elif db_location_count > 0:
                    print(f"  🎯 预测使用: 数据库位置数据 (优先级较低)")
                else:
                    print(f"  🎯 预测使用: 默认数据 (优先级最低)")
                    
            except Exception as e:
                print(f"  ❌ 分析失败: {e}")
    
    finally:
        conn.close()

def main():
    """主测试函数"""
    print("开始测试统一世界数据源...")
    
    # 测试各个组件
    service_works = test_world_data_service()
    visualization_works = test_world_map_visualization_with_unified_data()
    config_works = test_config_architect_world_map()
    
    # 分析数据源优先级
    analyze_data_source_priority()
    
    print(f"\n=== 测试总结 ===")
    
    if service_works:
        print("✅ WorldDataService工作正常")
        print("✅ 统一数据源获取成功")
    else:
        print("❌ WorldDataService有问题")
    
    if visualization_works:
        print("✅ 世界地图可视化使用统一数据成功")
    else:
        print("❌ 世界地图可视化仍有问题")
    
    if config_works:
        print("✅ ConfigArchitectAgent生成world_map数据")
    else:
        print("❌ ConfigArchitectAgent没有生成world_map数据")
    
    print(f"\n🎯 统一数据源状态:")
    if service_works and visualization_works:
        print("🎉 世界数据源统一成功！")
        print("📊 数据获取优先级: novel.config > 数据库 > 默认数据")
        print("🗺️ 世界地图可视化使用统一数据源")
    else:
        print("⚠️ 还有部分问题需要解决")

if __name__ == "__main__":
    main()
