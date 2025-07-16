import json
import re
from .base import BaseAgent
from ...db.models.novel import Chapter
from ...services.llm_service import LLMService

def _extract_json_from_markdown(text: str) -> str:
    """Finds and extracts a JSON object from a markdown code block."""
    # The pattern looks for a JSON block starting with ```json and ending with ```
    # It's non-greedy and handles various whitespace.
    match = re.search(r"```json\s*(\{.*?\})\s*```", text, re.DOTALL)
    if match:
        return match.group(1)
    # Fallback for cases where there are no markdown backticks
    if text.strip().startswith('{') and text.strip().endswith('}'):
        return text.strip()
    return text # Return original text if no JSON block is found

class WorldStateAgent(BaseAgent):
    """
    Extracts structured information about the world state from a chapter's text.
    """
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service

    def execute(self, chapter: Chapter) -> dict:
        """
        Processes a chapter and extracts world state information.

        Args:
            chapter: The chapter to analyze.

        Returns:
            A dictionary containing the extracted world state facts.
        """
        print(f"Executing WorldStateAgent for chapter: '{chapter.title}'")

        prompt = f"""
你是一位专业的世界构建分析师，负责从小说章节中提取关键的世界设定信息。你的任务是仔细阅读章节内容，并提取所有与故事世界相关的客观事实和细节。

**提取要求：**
1. 只关注客观事实，不要推断或主观解释
2. 只提取本章新出现的世界元素，不要重复已知信息
3. 如果本章没有新的世界元素信息，返回空的JSON对象
4. 确保提取的信息准确、具体且有助于构建连贯的世界观

**需要提取的世界元素类别：**

1. **地点信息(locations)**：
   - 新出现的地点名称及其详细描述
   - 地点的物理特征、文化背景、历史意义
   - 地点之间的空间关系和地理位置

2. **物品信息(items)**：
   - 重要物品、装备、工具、宝物等
   - 物品的外观、功能、来源和特殊属性
   - 物品在故事中的重要性和象征意义

3. **世界设定(lore)**：
   - 世界规则、自然法则、魔法系统
   - 历史事件、传说、预言
   - 社会制度、文化习俗、宗教信仰
   - 特殊种族、生物的特性和能力

4. **组织势力(factions)**：
   - 新出现的组织、帮派、国家、种族群体
   - 组织的结构、目标、信条和行为方式
   - 组织之间的关系和冲突

5. **环境变化(environment)**：
   - 气候、季节、天气的特殊变化
   - 自然灾害、异常现象
   - 环境对角色和情节的影响

### 章节内容 ###
---
{chapter.content}
---
### 章节内容结束 ###

现在，请从上述章节中提取世界状态信息，并以单一JSON对象的形式提供。确保信息详细、准确且有助于读者理解故事世界。

输出示例：
{{
  "locations": [
    {{"name": "玄天峰", "description": "位于东境最高的山脉，常年云雾缭绕，是修真者闭关的圣地。山顶有一块千年寒玉，可以增强修炼者的灵力。"}}
  ],
  "items": [
    {{"name": "破晓剑", "description": "主角在古墓中发现的上古神器，剑身透明如水晶，能吸收日月精华，剑气可斩断一切邪祟。"}}
  ],
  "lore": [
    "修真者必须在筑基期完成三次天劫洗礼，才能进入金丹期。",
    "东境的灵气浓度是西境的十倍，因此东境出现的修真天才远多于西境。"
  ],
  "factions": [
    {{"name": "天剑宗", "description": "东境最古老的修真门派，专修剑道，门规严苛，弟子需经历七重考验才能正式入门。"}}
  ],
  "environment": [
    "近日东境出现灵气潮汐现象，导致低阶修真者无法正常吸收灵气。"
  ]
}}
"""
        
        response_text = self.llm_service.generate_text(prompt, max_tokens=500)
        
        try:
            # First, extract the clean JSON string from the response
            json_str = _extract_json_from_markdown(response_text)
            extracted_data = json.loads(json_str)
            print("Successfully extracted world state data from chapter.")
            return extracted_data
        except json.JSONDecodeError:
            print(f"Error: WorldStateAgent failed to parse JSON from LLM response: {response_text}")
            return {} 