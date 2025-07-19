from typing import Dict, Any, List
from .base import BaseAgent
from ...services.llm_service import LLMService
import json


class ForeshadowTrackerAgent(BaseAgent):
    """
    伏笔跟踪代理，识别和跟踪故事中的伏笔和暗示
    """
    
    def __init__(self, llm_service: LLMService):
        super().__init__(llm_service)
        self.name = "ForeshadowTrackerAgent"
    
    def execute(self, chapter, *args, **kwargs) -> Dict[str, Any]:
        """
        从章节中识别伏笔和暗示
        
        Args:
            chapter: 章节对象，包含content属性
            
        Returns:
            伏笔跟踪信息
        """
        try:
            content = getattr(chapter, 'content', str(chapter))
            
            prompt = f"""
请从以下章节内容中识别伏笔和暗示，包括：

1. 新设置的伏笔（可能在后续章节中揭示）
2. 对之前伏笔的回应或揭示
3. 隐含的暗示和线索
4. 角色的暗示性对话或行为
5. 环境或物品的象征意义

章节内容：
{content}

请返回JSON格式的伏笔分析：
{{
    "new_foreshadows": [
        {{
            "content": "伏笔内容",
            "type": "dialogue/action/description/symbol",
            "importance": "high/medium/low",
            "potential_payoff": "可能的后续发展",
            "chapter_location": "在章节中的位置"
        }}
    ],
    "revealed_foreshadows": [
        {{
            "original_foreshadow": "之前的伏笔",
            "revelation": "如何揭示的",
            "satisfaction_level": "high/medium/low"
        }}
    ],
    "hints_and_clues": [
        {{
            "hint": "暗示内容",
            "significance": "重要性说明",
            "connection": "与其他情节的联系"
        }}
    ],
    "tracking_notes": "伏笔跟踪的总体评价和建议"
}}
"""
            
            response = self.llm_service.generate(prompt)
            
            # 尝试解析JSON响应
            try:
                foreshadow_data = json.loads(response)
                return foreshadow_data
            except json.JSONDecodeError:
                # 如果解析失败，返回原始响应
                return {
                    "new_foreshadows": [],
                    "revealed_foreshadows": [],
                    "hints_and_clues": [],
                    "tracking_notes": f"Failed to parse foreshadow analysis: {response}",
                    "parsing_error": True
                }
                
        except Exception as e:
            return {
                "new_foreshadows": [],
                "revealed_foreshadows": [],
                "hints_and_clues": [],
                "tracking_notes": f"Foreshadow tracking error: {str(e)}",
                "error": str(e)
            }