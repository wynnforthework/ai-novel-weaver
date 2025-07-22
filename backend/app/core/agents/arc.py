from .base import BaseAgent
from ...services.llm_service import LLMService
from ...services.agent_data_service import AgentDataService
from ...models.agent_data import AgentType, DataType
from ...schemas.novel import Novel
import logging

logger = logging.getLogger(__name__)

class ArcOutlineAgent(BaseAgent):
    """
    Generates the outline for a plot arc, covering 5-10 chapters.
    """
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service

    def execute(self, volume_blueprint: str, context: str, novel_id: int = None, db = None) -> str:
        """
        Generates a plot arc outline.
        
        Args:
            volume_blueprint: The blueprint of the current volume.
            context: The assembled context from the Memory Fabric.

        Returns:
            A string containing the outline for the plot arc.
        """
        print(f"Executing ArcOutlineAgent...")

        prompt = f"""
你是一位资深的小说情节架构师，专门负责设计引人入胜的情节弧线。你的任务是创建一个包含5-10个章节的完整情节弧线大纲，确保它既能独立成篇，又能无缝融入整体故事。

**输入信息:**

**卷本蓝图:**
```
{volume_blueprint}
```

**故事背景与当前状态:**
```
{context}
```

**情节弧线设计要求:**

1. **整体结构设计:**
   - 创建一个完整的情节弧线，包含明确的开端、发展、高潮和结尾
   - 设计5-10个章节，每个章节都有明确的叙事目的
   - 确保情节弧线既能独立成篇，又能自然融入卷本蓝图

2. **冲突设计:**
   - 设计一个核心冲突作为情节弧线的主线
   - 创建多层次的冲突：外部冲突(环境、对手)和内部冲突(心理、道德)
   - 确保冲突的升级是渐进的，有明确的因果关系

3. **章节规划:**
   - 为每个章节设计明确的情节点和目标
   - 确保章节之间的过渡自然流畅
   - 在关键章节设置转折点和悬念

4. **人物发展:**
   - 规划主要角色在此情节弧线中的成长轨迹
   - 设计能够展现角色性格和关系发展的场景
   - 确保角色的行动符合其已建立的性格和动机

5. **节奏控制:**
   - 平衡紧张场景和缓和场景
   - 为高潮部分设计足够的铺垫
   - 确保情节推进的速度适中，既不拖沓也不仓促

6. **与整体故事的连接:**
   - 确保此情节弧线与卷本蓝图的主题和目标一致
   - 设计与前序情节的自然衔接点
   - 为后续情节埋下伏笔和钩子

**输出格式:**
请提供一个详细的情节弧线大纲，包括:
1. 情节弧线的核心主题和目标
2. 主要冲突和发展轨迹
3. 5-10个章节的具体规划，每个章节包括:
   - 章节标题
   - 主要情节点
   - 角色发展
   - 与整体故事的关联

请确保你的大纲既有宏观视角，又有具体的章节细节，能够指导后续的章节创作。
"""

        arc_outline = self.llm_service.generate_text(
            prompt,
            max_tokens=3000,
            max_retries=2
        )

        print("Generated arc outline.")

        # 保存数据到数据库
        if novel_id and db:
            try:
                agent_data_service = AgentDataService(db)
                agent_data_service.save_agent_data(
                    novel_id=novel_id,
                    agent_type=AgentType.ARC_OUTLINE,
                    data_type=DataType.ARC_OUTLINE,
                    content={
                        "arc_outline": arc_outline,
                        "volume_blueprint": volume_blueprint,
                        "context": context
                    }
                )
                logger.info("✅ ArcOutlineAgent数据已保存到数据库")
            except Exception as e:
                logger.error(f"❌ 保存ArcOutlineAgent数据失败: {e}")

        return arc_outline