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

class CharacterAgent(BaseAgent):
    """
    Extracts and updates structured information about characters from a chapter's text.
    """
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service

    def execute(self, chapter: Chapter, existing_characters: list) -> dict:
        """
        Processes a chapter and extracts updates for character profiles.

        Args:
            chapter: The chapter to analyze.
            existing_characters: A list of known character names to focus on.

        Returns:
            A dictionary where keys are character names and values are their updates.
        """
        print(f"Executing CharacterAgent for chapter: '{chapter.title}'")

        prompt = f"""
你是一位专业的角色分析师，擅长捕捉小说人物的细微变化和发展。你的任务是仔细阅读章节内容，追踪人物的成长轨迹，提取所有与角色发展相关的新信息。

**分析对象：**
请只关注以下角色：{existing_characters}

**分析要求：**
1. 深入分析每个角色在本章的变化和发展
2. 提取具体、客观的信息，避免过度推断
3. 如果某个角色在本章没有明显变化或新信息，不要在结果中包含该角色
4. 如果所有角色都没有新信息，返回空的JSON对象
5. 确保提取的信息准确、具体且有助于理解角色的成长轨迹

**需要提取的角色信息类别：**

1. **新目标(new_goals)**：
   - 角色新产生的短期或长期目标
   - 目标的动机和紧迫性
   - 目标与角色价值观的关系

2. **关系变化(new_relationships)**：
   - 与其他角色的新建立或改变的关系
   - 关系变化的原因和表现形式
   - 关系变化对角色的影响

3. **性格特质(new_traits)**：
   - 新展现的性格特点、技能或缺陷
   - 特质展现的具体场景和触发条件
   - 特质与角色过去表现的一致性或变化

4. **关键行动(key_actions)**：
   - 角色在本章采取的重要行动
   - 行动的动机和后果
   - 行动反映的角色内心变化

5. **情感变化(emotional_changes)**：
   - 角色情绪状态的重要变化
   - 情感变化的原因和表现
   - 情感变化对角色决策的影响

6. **内心冲突(inner_conflicts)**：
   - 角色面临的内心矛盾和挣扎
   - 冲突的本质和解决方向
   - 冲突对角色成长的意义

7. **重要对话(key_dialogues)**：
   - 揭示角色性格或推动情节的关键对话
   - 对话中展现的态度和立场
   - 对话对角色关系的影响

### 章节内容 ###
---
{chapter.content}
---
### 章节内容结束 ###

现在，请从上述章节中提取角色信息更新，并以单一JSON对象的形式提供。确保信息详细、准确且有助于理解角色的发展轨迹。

输出示例：
{{
  "林逸": {{
    "new_goals": ["决心寻找失落的天机秘籍，以提升修为突破瓶颈。", "计划前往北境寻找师父的下落。"],
    "key_actions": ["在危急时刻挺身而出保护了村民，展现了勇气。", "冒险进入禁地探索，不顾长老的警告。"],
    "new_traits": ["展现出过人的剑法悟性，能够在短时间内掌握复杂招式。"],
    "emotional_changes": ["面对师妹的质疑，首次表现出内心的不安和自我怀疑。"],
    "inner_conflicts": ["在遵守门规和救助无辜之间陷入两难抉择。"]
  }},
  "柳青": {{
    "new_relationships": ["对林逸的态度从敌视转变为勉强认可，开始愿意并肩作战。"],
    "key_dialogues": ["'我不是为了你，而是为了守护这片土地'——表明她虽然同意合作，但仍保持距离。"]
  }}
}}
"""
        
        response_text = self.llm_service.generate_text(prompt, max_tokens=1000)
        
        try:
            # First, extract the clean JSON string from the response
            json_str = _extract_json_from_markdown(response_text)
            extracted_data = json.loads(json_str)
            print("Successfully extracted character data from chapter.")
            return extracted_data
        except json.JSONDecodeError:
            print(f"Error: CharacterAgent failed to parse JSON from LLM response: {response_text}")
            return {} 