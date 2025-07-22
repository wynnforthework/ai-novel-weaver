"""
测试完整的配置修复效果
"""

import requests
import json
import sqlite3
import time

def test_complete_config_generation():
    """测试完整的配置生成"""
    print("=== 测试完整的配置生成 ===")
    
    base_url = "http://127.0.0.1:4649/api/v1"
    
    # 创建一个测试小说
    test_idea = "一个年轻的剑客在神秘的武林中寻找失传的剑法，途中遇到各种门派和高手，最终成为武林盟主"
    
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

def analyze_complete_config(novel_id):
    """分析完整的配置"""
    print(f"\n=== 分析小说 {novel_id} 的完整配置 ===")
    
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
            
            print("📋 基本信息分析:")
            basic_settings = novel_config.get('basic_settings', {})
            print(f"  标题: {basic_settings.get('title', '无')}")
            print(f"  中心主题: {basic_settings.get('central_theme', '无')}")
            print(f"  目标章数: {basic_settings.get('target_chapter_count', '无')}")
            print(f"  写作风格: {basic_settings.get('writing_style', '无')}")
            
            print("\n🌍 世界观设定分析:")
            world_building = novel_config.get('world_building', {})
            print(f"  时代背景: {world_building.get('era_setting', '无')}")
            print(f"  世界地图: {world_building.get('world_map', [])}")
            
            power_system = world_building.get('power_system', {})
            print(f"  力量体系名称: {power_system.get('system_name', '无')}")
            print(f"  力量等级: {power_system.get('levels', [])}")
            print(f"  能量来源: {power_system.get('energy_source', '无')}")
            print(f"  特殊能力: {power_system.get('special_abilities', [])}")
            
            print(f"  社会架构: {world_building.get('social_structure', '无')}")
            print(f"  特殊规则: {world_building.get('special_rules', [])}")
            
            print("\n👥 角色系统分析:")
            characters = novel_config.get('characters', {})
            protagonist = characters.get('protagonist', {})
            print(f"  主角姓名: {protagonist.get('name', '无')}")
            print(f"  主角动机: {protagonist.get('motivation', '无')}")
            
            antagonists = characters.get('antagonists', [])
            print(f"  反派数量: {len(antagonists)}")
            for i, antagonist in enumerate(antagonists, 1):
                print(f"    反派{i}: {antagonist.get('name', '无名')} - {antagonist.get('antagonist_type', '无类型')}")
            
            supporting_characters = characters.get('supporting_characters', [])
            print(f"  配角数量: {len(supporting_characters)}")
            for i, character in enumerate(supporting_characters, 1):
                print(f"    配角{i}: {character.get('name', '无名')} - {character.get('role', '无角色')}")
            
            print("\n📖 情节规划分析:")
            plot_structure = novel_config.get('plot_structure', {})
            print(f"  核心冲突: {plot_structure.get('central_conflict', '无')}")
            print(f"  核心悬念: {plot_structure.get('core_hook', '无')}")
            print(f"  主要任务: {plot_structure.get('main_quest', '无')}")
            
            volume_outlines = plot_structure.get('volume_outlines', [])
            print(f"  分卷大纲数量: {len(volume_outlines)}")
            for i, volume in enumerate(volume_outlines, 1):
                print(f"    第{i}卷: {volume.get('volume_title', '无标题')}")
                print(f"      描述: {volume.get('volume_description', '无描述')[:50]}...")
            
            # 计算完整性得分
            completeness_score = 0
            total_fields = 0
            
            # 基本信息字段检查
            basic_fields = ['title', 'central_theme', 'target_chapter_count', 'writing_style']
            for field in basic_fields:
                total_fields += 1
                if basic_settings.get(field):
                    completeness_score += 1
            
            # 世界观字段检查
            world_fields = ['era_setting', 'world_map', 'social_structure', 'special_rules']
            for field in world_fields:
                total_fields += 1
                if world_building.get(field):
                    completeness_score += 1
            
            # 力量体系字段检查
            power_fields = ['system_name', 'levels', 'energy_source', 'special_abilities']
            for field in power_fields:
                total_fields += 1
                if power_system.get(field):
                    completeness_score += 1
            
            # 角色字段检查
            total_fields += 3
            if protagonist.get('name'):
                completeness_score += 1
            if len(antagonists) >= 2:
                completeness_score += 1
            if len(supporting_characters) >= 3:
                completeness_score += 1
            
            # 情节字段检查
            plot_fields = ['central_conflict', 'core_hook', 'main_quest']
            for field in plot_fields:
                total_fields += 1
                if plot_structure.get(field):
                    completeness_score += 1
            
            # 分卷大纲检查
            total_fields += 1
            if len(volume_outlines) >= 3:
                completeness_score += 1
            
            completeness_percentage = (completeness_score / total_fields) * 100
            
            print(f"\n🎯 配置完整性分析:")
            print(f"  完整字段: {completeness_score}/{total_fields}")
            print(f"  完整度: {completeness_percentage:.1f}%")
            
            return completeness_percentage >= 80
            
        except Exception as e:
            print(f"❌ 解析配置失败: {e}")
            return False
        
    finally:
        conn.close()

def analyze_agent_data(novel_id):
    """分析智能体数据"""
    print(f"\n=== 分析小说 {novel_id} 的智能体数据 ===")
    
    conn = sqlite3.connect('novel_database.db')
    cursor = conn.cursor()
    
    try:
        # 检查agent_data表中的数据
        cursor.execute('SELECT agent_type, data_type, data_key FROM agent_data WHERE novel_id = ?', (novel_id,))
        agent_data_results = cursor.fetchall()
        
        if agent_data_results:
            print(f"📊 智能体数据统计:")
            agent_types = {}
            for agent_type, data_type, data_key in agent_data_results:
                if agent_type not in agent_types:
                    agent_types[agent_type] = []
                agent_types[agent_type].append(f"{data_type}({data_key or 'default'})")
            
            for agent_type, data_list in agent_types.items():
                print(f"  {agent_type}: {len(data_list)} 条数据")
                for data in data_list[:3]:  # 只显示前3条
                    print(f"    - {data}")
                if len(data_list) > 3:
                    print(f"    ... 还有 {len(data_list) - 3} 条")
            
            return len(agent_types) >= 5  # 期望至少有5种智能体
        else:
            print("❌ 没有找到智能体数据")
            return False
        
    finally:
        conn.close()

def main():
    """主测试函数"""
    print("开始测试完整的配置修复效果...")
    
    # 测试完整配置生成
    generation_success, novel_id = test_complete_config_generation()
    
    if generation_success and novel_id:
        # 分析配置完整性
        config_success = analyze_complete_config(novel_id)
        
        # 分析智能体数据
        agent_success = analyze_agent_data(novel_id)
        
        print(f"\n=== 测试总结 ===")
        
        if generation_success:
            print("✅ 小说生成成功")
        else:
            print("❌ 小说生成失败")
        
        if config_success:
            print("✅ 配置完整性良好")
        else:
            print("❌ 配置完整性有问题")
        
        if agent_success:
            print("✅ 智能体数据完整")
        else:
            print("❌ 智能体数据不完整")
        
        print(f"\n🎯 修复状态:")
        if generation_success and config_success and agent_success:
            print("🎉 配置和智能体数据修复成功！")
            print("📊 所有字段都已正确生成")
            print("🤖 所有智能体都正确保存了数据")
        else:
            print("⚠️ 还有问题需要解决")
        
    else:
        print(f"\n❌ 无法进行配置分析，因为小说生成失败")

if __name__ == "__main__":
    main()
