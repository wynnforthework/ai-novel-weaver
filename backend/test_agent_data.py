"""
测试智能体数据系统
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.db.session import SessionLocal
from app.services.agent_data_service import AgentDataService
from app.models.agent_data import AgentType, DataType, SessionType
from app.models.novel import Novel

def test_agent_data_service():
    """测试智能体数据服务"""
    db = SessionLocal()
    
    try:
        # 获取第一个小说
        novel = db.query(Novel).first()
        if not novel:
            print("❌ 没有找到小说，请先创建一个小说")
            return
        
        print(f"✅ 找到小说: {novel.title} (ID: {novel.id})")
        
        # 创建智能体数据服务
        agent_data_service = AgentDataService(db)
        
        # 测试保存配置数据
        test_config = {
            "novel_config": {
                "basic_settings": {
                    "title": "测试小说",
                    "genre": "玄幻",
                    "theme": "成长与冒险"
                }
            }
        }
        
        print("📝 保存测试配置数据...")
        config_data = agent_data_service.save_agent_data(
            novel_id=novel.id,
            agent_type=AgentType.CONFIG_ARCHITECT,
            data_type=DataType.NOVEL_CONFIG,
            content=test_config
        )
        print(f"✅ 配置数据已保存，ID: {config_data.id}")
        
        # 测试保存故事蓝图数据
        test_blueprint = {
            "blueprint": "这是一个测试故事蓝图",
            "concept": "测试概念"
        }
        
        print("📝 保存测试故事蓝图...")
        blueprint_data = agent_data_service.save_agent_data(
            novel_id=novel.id,
            agent_type=AgentType.STORY_BLUEPRINT,
            data_type=DataType.STORY_BLUEPRINT,
            content=test_blueprint
        )
        print(f"✅ 故事蓝图已保存，ID: {blueprint_data.id}")
        
        # 测试保存角色数据
        test_character = {
            "name": "测试主角",
            "description": "一个勇敢的年轻人",
            "personality_traits": ["勇敢", "善良"]
        }
        
        print("📝 保存测试角色数据...")
        character_data = agent_data_service.save_agent_data(
            novel_id=novel.id,
            agent_type=AgentType.CHARACTER,
            data_type=DataType.CHARACTER_PROFILE,
            data_key="测试主角",
            content=test_character
        )
        print(f"✅ 角色数据已保存，ID: {character_data.id}")
        
        # 测试创建会话
        print("📝 创建测试会话...")
        session = agent_data_service.create_agent_session(
            novel_id=novel.id,
            session_type=SessionType.INITIALIZATION,
            agent_type=AgentType.CONFIG_ARCHITECT,
            input_data={"command": "创建测试配置"}
        )
        print(f"✅ 会话已创建，ID: {session.id}")
        
        # 完成会话
        print("📝 完成测试会话...")
        completed_session = agent_data_service.complete_agent_session(
            session_id=session.id,
            output_data=test_config,
            execution_time=1500
        )
        print(f"✅ 会话已完成，状态: {completed_session.status}")
        
        # 测试获取数据
        print("📝 获取智能体数据...")
        all_data = agent_data_service.get_all_agent_data_for_novel(novel.id)
        print(f"✅ 获取到 {len(all_data)} 种智能体数据:")
        for agent_type, data in all_data.items():
            print(f"  - {agent_type}: {len(data)} 种数据类型")
        
        # 测试获取会话
        print("📝 获取会话历史...")
        sessions = agent_data_service.get_agent_sessions(novel.id)
        print(f"✅ 获取到 {len(sessions)} 个会话")
        
        print("\n🎉 所有测试通过！智能体数据系统工作正常。")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_agent_data_service()
