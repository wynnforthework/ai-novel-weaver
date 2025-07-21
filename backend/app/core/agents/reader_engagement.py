from typing import Dict, Any, List
from .base import BaseAgent
from ...services.llm_service import LLMService
import json


class ReaderEngagementAgent(BaseAgent):
    """
    读者参与度评估代理，评估章节内容对读者的吸引力
    """
    
    def __init__(self, llm_service: LLMService):
        super().__init__(llm_service)
        self.name = "ReaderEngagementAgent"
    
    def execute(self, chapter_content, *args, **kwargs) -> Dict[str, Any]:
        """
        评估章节内容的读者参与度
        
        Args:
            chapter_content: 章节内容
            
        Returns:
            读者参与度评估结果
        """
        try:
            content = getattr(chapter_content, 'content', str(chapter_content))
            
            prompt = f"""
请从读者的角度评估以下章节内容的吸引力和参与度，考虑：

1. 开头是否吸引人
2. 情节是否引人入胜
3. 冲突和悬念的设置
4. 角色的魅力和可信度
5. 情感共鸣程度
6. 阅读节奏和流畅度
7. 结尾是否让人想继续阅读

章节内容：
{content}

请返回JSON格式的参与度评估：
{{
    "engagement_scores": {{
        "opening_hook": 0.8,
        "plot_interest": 0.7,
        "conflict_tension": 0.8,
        "character_appeal": 0.7,
        "emotional_resonance": 0.6,
        "pacing": 0.8,
        "ending_hook": 0.7
    }},
    "overall_engagement": 0.73,
    "strengths": ["章节的优点列表"],
    "weaknesses": ["需要改进的地方"],
    "reader_feedback": {{
        "likely_reactions": ["读者可能的反应"],
        "engagement_level": "high/medium/low",
        "retention_probability": 0.8
    }},
    "improvement_suggestions": [
        "具体的改进建议"
    ],
    "target_audience_fit": {{
        "age_group": "适合的年龄群体",
        "genre_expectations": "是否符合类型期待",
        "market_appeal": "市场吸引力评估"
    }}
}}
"""
            
            response = self.llm_service.generate_text(prompt)
            
            # 尝试解析JSON响应
            try:
                engagement_data = json.loads(response)
                return engagement_data
            except json.JSONDecodeError:
                # 如果解析失败，返回原始响应
                return {
                    "engagement_scores": {
                        "opening_hook": 0.5,
                        "plot_interest": 0.5,
                        "conflict_tension": 0.5,
                        "character_appeal": 0.5,
                        "emotional_resonance": 0.5,
                        "pacing": 0.5,
                        "ending_hook": 0.5
                    },
                    "overall_engagement": 0.5,
                    "strengths": [],
                    "weaknesses": ["Analysis parsing failed"],
                    "reader_feedback": {
                        "likely_reactions": ["Unknown due to parsing error"],
                        "engagement_level": "unknown",
                        "retention_probability": 0.5
                    },
                    "improvement_suggestions": ["Review analysis output"],
                    "target_audience_fit": {
                        "age_group": "unknown",
                        "genre_expectations": "unknown",
                        "market_appeal": "unknown"
                    },
                    "parsing_error": True,
                    "raw_response": response
                }
                
        except Exception as e:
            return {
                "engagement_scores": {
                    "opening_hook": 0.0,
                    "plot_interest": 0.0,
                    "conflict_tension": 0.0,
                    "character_appeal": 0.0,
                    "emotional_resonance": 0.0,
                    "pacing": 0.0,
                    "ending_hook": 0.0
                },
                "overall_engagement": 0.0,
                "strengths": [],
                "weaknesses": [f"Reader engagement analysis error: {str(e)}"],
                "reader_feedback": {
                    "likely_reactions": ["Error in analysis"],
                    "engagement_level": "error",
                    "retention_probability": 0.0
                },
                "improvement_suggestions": ["Fix analysis error and try again"],
                "target_audience_fit": {
                    "age_group": "error",
                    "genre_expectations": "error",
                    "market_appeal": "error"
                },
                "error": str(e)
            }