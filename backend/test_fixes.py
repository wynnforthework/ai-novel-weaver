"""
测试修复效果
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.db.session import SessionLocal
from app.core.agents.config_architect import ConfigArchitectAgent
from app.services.llm_service import LLMService
from app.services.agent_data_service import AgentDataService
from app.models.agent_data import AgentType, DataType
from app.models.novel import Novel
import json

def test_config_architect():
    """测试ConfigArchitectAgent生成完整配置"""
    print("=== 测试ConfigArchitectAgent ===")
    
    db = SessionLocal()
    try:
        # 创建LLM服务
        llm_service = LLMService()
        
        # 创建ConfigArchitectAgent
        config_architect = ConfigArchitectAgent(llm_service)
        
        # 测试生成配置
        user_command = "创建一个现代都市修仙小说的完整配置，主角名叫张三，是一个程序员"
        current_config = {}
        
        print("正在生成配置...")
        try:
            result = config_architect.execute(user_command, current_config)
            print("✅ 配置生成成功")
            
            # 检查配置完整性
            if 'novel_config' in result:
                novel_config = result['novel_config']
                print("✅ novel_config字段存在")
                
                # 检查必需字段
                required_fields = [
                    'basic_settings',
                    'world_building', 
                    'characters',
                    'plot_structure'
                ]
                
                for field in required_fields:
                    if field in novel_config:
                        print(f"✅ {field}字段存在")
                        
                        if field == 'characters' and 'protagonist' in novel_config[field]:
                            protagonist = novel_config[field]['protagonist']
                            if 'name' in protagonist:
                                print(f"✅ 主角姓名: {protagonist['name']}")
                            else:
                                print("❌ 主角姓名缺失")
                        
                    else:
                        print(f"❌ {field}字段缺失")
                
                print("\n生成的配置结构:")
                print(json.dumps(result, indent=2, ensure_ascii=False))
                
            else:
                print("❌ novel_config字段缺失")
                
        except Exception as e:
            print(f"❌ 配置生成失败: {e}")
            
    finally:
        db.close()

def test_agent_data_retrieval():
    """测试智能体数据获取"""
    print("\n=== 测试智能体数据获取 ===")
    
    db = SessionLocal()
    try:
        agent_data_service = AgentDataService(db)
        
        # 获取第一个小说的智能体数据
        novel = db.query(Novel).first()
        if novel:
            print(f"测试小说: {novel.title} (ID: {novel.id})")
            
            # 获取所有智能体数据
            all_data = agent_data_service.get_all_agent_data_for_novel(novel.id)
            
            if all_data:
                print(f"✅ 找到 {len(all_data)} 种智能体数据:")
                for agent_type, data in all_data.items():
                    print(f"  - {agent_type}: {len(data)} 种数据类型")
                    for data_type, type_data in data.items():
                        print(f"    - {data_type}: {len(type_data)} 个数据项")
            else:
                print("❌ 没有找到智能体数据")
                
            # 获取会话历史
            sessions = agent_data_service.get_agent_sessions(novel.id)
            print(f"✅ 找到 {len(sessions)} 个会话记录")
            
        else:
            print("❌ 没有找到小说")
            
    finally:
        db.close()

def test_character_data_consistency():
    """测试角色数据一致性"""
    print("\n=== 测试角色数据一致性 ===")
    
    db = SessionLocal()
    try:
        # 查找有完整novel_config的小说
        novels = db.query(Novel).all()
        
        for novel in novels:
            if novel.config and 'novel_config' in novel.config:
                novel_config = novel.config['novel_config']
                if 'characters' in novel_config and 'protagonist' in novel_config['characters']:
                    protagonist = novel_config['characters']['protagonist']
                    config_name = protagonist.get('name', '未知')
                    
                    print(f"\n小说: {novel.title}")
                    print(f"  配置中主角名: {config_name}")
                    
                    # 检查智能体数据中的角色名
                    agent_data_service = AgentDataService(db)
                    character_data = agent_data_service.get_agent_data(
                        novel.id, 
                        agent_type=AgentType.CHARACTER,
                        data_type=DataType.CHARACTER_PROFILE
                    )
                    
                    if character_data:
                        print(f"  智能体角色数据:")
                        for data in character_data:
                            print(f"    - {data.data_key}: {data.content.get('name', '未知')}")
                    else:
                        print("  无智能体角色数据")
                        
    finally:
        db.close()

if __name__ == "__main__":
    print("开始测试修复效果...")
    
    # test_config_architect()
    test_agent_data_retrieval()
    test_character_data_consistency()
    
    print("\n=== 测试完成 ===")
