from typing import Dict, Any, List
from .base import BaseAgent
from ...services.llm_service import LLMService
import json


class TimelineAgent(BaseAgent):
    """
    时间线管理代理，跟踪和维护故事的时间线一致性
    """
    
    def __init__(self, llm_service: LLMService):
        super().__init__(llm_service)
        self.name = "TimelineAgent"
    
    def execute(self, chapter, *args, **kwargs) -> Dict[str, Any]:
        """
        从章节中提取时间线信息并更新时间线
        
        Args:
            chapter: 章节对象，包含content属性
            
        Returns:
            时间线更新信息
        """
        try:
            content = getattr(chapter, 'content', str(chapter))
            
            prompt = f"""
请从以下章节内容中提取时间线信息，包括：

1. 具体的时间点（日期、时间）
2. 时间跨度（持续多长时间）
3. 时间顺序（与之前事件的关系）
4. 重要的时间节点
5. 时间相关的事件

章节内容：
{content}

请返回JSON格式的时间线信息：
{{
    "time_points": [
        {{
            "event": "事件描述",
            "time": "具体时间",
            "duration": "持续时间",
            "importance": "high/medium/low"
        }}
    ],
    "timeline_updates": {{
        "new_events": ["新增的时间线事件"],
        "time_conflicts": ["发现的时间冲突"],
        "timeline_notes": "时间线相关的注释"
    }},
    "consistency_check": {{
        "is_consistent": true,
        "issues": ["时间线问题列表"],
        "suggestions": ["改进建议"]
    }}
}}
"""
            
            response = self.llm_service.generate(prompt)
            
            # 尝试解析JSON响应
            try:
                timeline_data = json.loads(response)
                return timeline_data
            except json.JSONDecodeError:
                # 如果解析失败，返回原始响应
                return {
                    "timeline_updates": {
                        "raw_response": response,
                        "parsing_error": "Failed to parse JSON response"
                    },
                    "consistency_check": {
                        "is_consistent": False,
                        "issues": ["Timeline extraction failed"],
                        "suggestions": ["Review chapter content for time references"]
                    }
                }
                
        except Exception as e:
            return {
                "timeline_updates": {
                    "error": str(e)
                },
                "consistency_check": {
                    "is_consistent": False,
                    "issues": [f"Timeline agent error: {str(e)}"],
                    "suggestions": ["Check chapter content and try again"]
                }
            }