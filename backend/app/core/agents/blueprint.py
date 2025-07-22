from .base import BaseAgent
from ...services.llm_service import LLMService
from ...services.agent_data_service import AgentDataService
from ...models.agent_data import AgentType, DataType
from typing import Optional
from sqlalchemy.orm import Session
import logging

logger = logging.getLogger(__name__)

class StoryBlueprintAgent(BaseAgent):
    """
    An agent that takes a high-level concept and generates a structured, multi-volume story blueprint for a web novel.
    """
    def __init__(self, llm_service: LLMService):
        super().__init__(llm_service)

    def execute(self, concept: str, pacing_metadata: Optional[dict] = None, novel_config: Optional[dict] = None, novel_id: Optional[int] = None, db: Optional[Session] = None) -> str:
        """
        Generates the story blueprint.

        Args:
            concept: The high-level idea for the novel.
            pacing_metadata: Optional data about pacing, e.g., target word count.
            novel_config: The novel configuration containing world_building, characters, etc.

        Returns:
            A string containing the structured story blueprint.
        """

        # 提取novel_config中的关键信息
        world_building = {}
        characters = {}
        plot_structure = {}

        if novel_config:
            world_building = novel_config.get('world_building', {})
            characters = novel_config.get('characters', {})
            plot_structure = novel_config.get('plot_structure', {})

        # 构建包含配置信息的prompt
        config_context = ""
        if world_building:
            config_context += f"\n**世界设定：**\n"
            if world_building.get('world_map'):
                config_context += f"- 主要地点：{', '.join(world_building['world_map'])}\n"
            if world_building.get('location'):
                config_context += f"- 核心地点：{world_building['location']}\n"
            if world_building.get('setting'):
                config_context += f"- 世界背景：{world_building['setting']}\n"
            if world_building.get('time_period'):
                config_context += f"- 时代背景：{world_building['time_period']}\n"
            if world_building.get('power_system'):
                config_context += f"- 力量体系：{world_building['power_system']}\n"

        if characters:
            config_context += f"\n**角色设定：**\n"
            if characters.get('protagonist'):
                protagonist = characters['protagonist']
                if isinstance(protagonist, dict):
                    config_context += f"- 主角：{protagonist.get('name', '未命名')} - {protagonist.get('description', '无描述')}\n"
                else:
                    config_context += f"- 主角：{protagonist}\n"
            if characters.get('antagonists'):
                config_context += f"- 反派：{characters['antagonists']}\n"

        if plot_structure:
            config_context += f"\n**情节结构：**\n"
            if plot_structure.get('main_conflict'):
                config_context += f"- 主要冲突：{plot_structure['main_conflict']}\n"
            if plot_structure.get('core_hook'):
                config_context += f"- 核心悬念：{plot_structure['core_hook']}\n"
            if plot_structure.get('main_quest'):
                config_context += f"- 主线任务：{plot_structure['main_quest']}\n"

        prompt = f"""
你是一位资深的网络小说策划大师，擅长创作引人入胜的长篇史诗故事。你的任务是将一个简单的概念扩展成宏大的多卷本故事蓝图，确保每一卷都有强烈的戏剧冲突和读者粘性。

**核心概念:**
{concept}
{config_context}

**重要要求：**
- 必须基于上述世界设定、角色设定和情节结构来构建故事蓝图
- 蓝图中的地点必须使用配置中的主要地点
- 角色发展必须与配置中的角色设定保持一致
- 情节发展必须围绕配置中的主要冲突和核心悬念展开

**创作要求:**

**1. 故事架构设计:**
- 将故事分为至少3-5个独立但相互关联的卷本
- 每卷都要有独立的主线冲突，同时推进整体故事弧线
- 确保每卷结尾都有强烈的悬念钩子，让读者欲罢不能

**2. 人物成长轨迹:**
- 主角必须在每卷中面临不同层次的挑战：个人成长、能力提升、价值观冲突
- 设计至少3-5个核心配角，每个都有独特的人格魅力和成长弧线
- 反派角色要有深度和复杂动机，不能是脸谱化的存在

**3. 世界观构建:**
- 创建一个有层次感的世界：从个人圈子到更广阔的世界格局
- 设计独特的力量体系/社会制度/文化背景
- 每卷逐步揭示世界的更深层秘密，保持神秘感

**4. 情节节奏控制:**
- 每卷内部要有"起承转合"的完整结构
- 设计多条并行的故事线，在关键时刻汇聚产生爆点
- 平衡日常温馨与激烈冲突，给读者情感缓冲

**5. 读者吸引力要素:**
- 每卷都要有至少2-3个让读者"爽"的高潮时刻
- 设计悬念和伏笔，让读者产生"还想看下去"的冲动
- 加入情感共鸣点：友情、爱情、师徒情、家族情等

**6. 输出格式:**
```
# 故事总览
[整体故事的核心主题和最终目标]

## 第一卷：[卷名]
**主题:** [本卷的核心主题]
**主要冲突:** [本卷的核心矛盾]
**人物成长:** [主角在本卷的成长轨迹]
**世界揭示:** [本卷揭示的世界观要素]
**情节弧线:** [详细的起承转合]
**悬念钩子:** [卷末的悬念设置]

[重复其他卷的格式]

## 整体伏笔线索
[贯穿全书的重要伏笔和线索]
```

现在开始创作这个宏大的故事蓝图，记住：每一个细节都要为"让读者欲罢不能"这个目标服务！
"""
        
        print("Generating story blueprint from concept...")
        blueprint = self.llm_service.generate_text(prompt, max_tokens=4000)

        # 检查LLM是否返回错误
        if blueprint.startswith("Error:"):
            print(f"LLM返回错误: {blueprint}")
            # 检查是否是致命错误
            from ...utils.llm_error_handler import is_fatal_error
            if is_fatal_error(blueprint):
                raise Exception(f"LLM服务致命错误: {blueprint}")
            # 对于其他错误，返回fallback
            return f"故事蓝图生成失败，请重试。错误信息：{blueprint}"

        print("Successfully generated story blueprint.")

        # 保存数据到数据库
        if novel_id and db:
            try:
                agent_data_service = AgentDataService(db)
                agent_data_service.save_agent_data(
                    novel_id=novel_id,
                    agent_type=AgentType.STORY_BLUEPRINT,
                    data_type=DataType.STORY_BLUEPRINT,
                    content={"blueprint": blueprint, "concept": concept}
                )
                logger.info("✅ StoryBlueprintAgent数据已保存到数据库")
            except Exception as e:
                logger.error(f"❌ 保存StoryBlueprintAgent数据失败: {e}")

        return blueprint