from .base import BaseAgent
from ...services.llm_service import LLMService
from ...services.agent_data_service import AgentDataService
from ...models.agent_data import AgentType, DataType
import logging

logger = logging.getLogger(__name__)

class SummaryAgent(BaseAgent):
    """
    Generates a detailed summary for a single chapter based on an arc outline and context.
    """
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service

    def execute(self, arc_outline: str, context: str, novel_id: int = None, db = None, chapter_number: int = None) -> str:
        """
        Creates a chapter summary by calling the LLM.
        """
        print(f"Executing SummaryAgent with arc outline: '{arc_outline}'")

        prompt = f"""
你是一位经验丰富的网络小说编剧，专门负责设计引人入胜的章节大纲。你的任务是为即将创作的章节写一个详细的剧情摘要，这个摘要将指导内容生成智能体创作出高质量的章节内容。

### 已有故事背景 ###
{context}

### 当前情节弧线大纲 ###
{arc_outline}

### 章节摘要创作要求 ###

**1. 情节推进策略:**
- 确保本章节在整体故事弧线中有明确的作用和意义
- 设计至少1-2个具体的情节转折点或冲突升级
- 每个章节都要有"钩子"：开头抓住读者，结尾留下悬念

**2. 人物塑造重点:**
- 明确本章节主要展现哪个角色的什么特质
- 设计具体的人物行动和对话来展现性格
- 如果有人物关系发展，要具体描述互动场景

**3. 情感节奏控制:**
- 明确本章节的主要情感基调（紧张、温馨、激动、悲伤等）
- 设计情感起伏：从什么情绪状态开始，经历什么变化，以什么情绪结束
- 加入能引起读者共鸣的情感触发点

**4. 场景和氛围设计:**
- 具体描述主要场景的环境特点
- 设计能够烘托情节和情感的环境细节
- 考虑场景转换的节奏和逻辑

**5. 对话和冲突设计:**
- 如果有重要对话，概述对话的核心内容和目的
- 设计具体的冲突形式：内心冲突、人际冲突、环境冲突等
- 确保冲突有合理的起因、发展和（部分）解决

**6. 悬念和伏笔:**
- 设计本章节要埋下的伏笔或要揭示的线索
- 明确章节结尾的悬念设置，让读者想继续阅读
- 考虑与前面章节的呼应和与后续章节的铺垫

### 输出要求 ###
请写一个详细的章节摘要（200-300字），包含：
- 具体的情节发展
- 主要人物的行动和心理变化
- 关键场景和对话要点
- 情感节奏和氛围营造
- 章节结尾的悬念设置

记住：这个摘要要足够详细和具体，让内容生成智能体能够据此创作出生动、引人入胜的章节内容！

现在开始创作下一章节的详细摘要：
        """

        summary = self.llm_service.generate_text(prompt, max_tokens=250)

        print(f"Generated summary (from LLM): '{summary}'")

        # 保存数据到数据库
        if novel_id and db:
            try:
                agent_data_service = AgentDataService(db)
                data_key = f"chapter_{chapter_number}" if chapter_number else "summary"
                agent_data_service.save_agent_data(
                    novel_id=novel_id,
                    agent_type=AgentType.SUMMARY,
                    data_type=DataType.CHAPTER_SUMMARY,
                    data_key=data_key,
                    content={
                        "summary": summary,
                        "arc_outline": arc_outline,
                        "context": context,
                        "chapter_number": chapter_number
                    }
                )
                logger.info(f"✅ SummaryAgent数据已保存到数据库 (章节{chapter_number})")
            except Exception as e:
                logger.error(f"❌ 保存SummaryAgent数据失败: {e}")

        return summary