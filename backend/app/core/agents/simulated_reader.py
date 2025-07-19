from typing import Dict, Any, List
from .base import BaseAgent
from ...services.llm_service import LLMService
import json


class SimulatedReaderAgent(BaseAgent):
    """
    模拟读者代理，从不同类型读者的角度评估章节内容
    """
    
    def __init__(self, llm_service: LLMService):
        super().__init__(llm_service)
        self.name = "SimulatedReaderAgent"
    
    def execute(self, chapter_content, reader_type="general", *args, **kwargs) -> Dict[str, Any]:
        """
        模拟不同类型读者对章节内容的反应
        
        Args:
            chapter_content: 章节内容
            reader_type: 读者类型 (general, young_adult, mature, genre_fan, casual)
            
        Returns:
            模拟读者反馈
        """
        try:
            content = getattr(chapter_content, 'content', str(chapter_content))
            
            reader_profiles = {
                "general": "普通读者，对各种类型的小说都有一定接受度",
                "young_adult": "年轻读者，喜欢快节奏、有趣的情节",
                "mature": "成熟读者，更注重深度和文学性",
                "genre_fan": "类型小说爱好者，熟悉该类型的套路和期待",
                "casual": "休闲读者，主要为了娱乐和放松"
            }
            
            profile = reader_profiles.get(reader_type, reader_profiles["general"])
            
            prompt = f"""
请以{profile}的身份，阅读以下章节内容并给出真实的读者反馈：

章节内容：
{content}

请从以下角度给出反馈：
1. 第一印象和整体感受
2. 最吸引人的部分
3. 最无聊或困惑的部分
4. 对角色的看法
5. 对情节发展的期待
6. 是否会继续阅读
7. 推荐给朋友的可能性

请返回JSON格式的读者反馈：
{{
    "reader_profile": "{reader_type}",
    "overall_rating": 4.2,
    "first_impression": "第一印象描述",
    "emotional_response": {{
        "excitement": 0.8,
        "curiosity": 0.7,
        "satisfaction": 0.6,
        "confusion": 0.2,
        "boredom": 0.1
    }},
    "highlights": [
        "最喜欢的部分1",
        "最喜欢的部分2"
    ],
    "concerns": [
        "担心或不满的地方1",
        "担心或不满的地方2"
    ],
    "character_reactions": {{
        "favorite_character": "最喜欢的角色",
        "character_feedback": "对角色的具体看法"
    }},
    "plot_expectations": [
        "对后续情节的期待1",
        "对后续情节的期待2"
    ],
    "reading_experience": {{
        "pacing": "节奏感受",
        "engagement_level": "high/medium/low",
        "difficulty": "阅读难度",
        "enjoyment": "享受程度"
    }},
    "continuation_likelihood": 0.8,
    "recommendation_score": 0.7,
    "detailed_feedback": "详细的读者感受和建议",
    "target_audience_match": "是否符合目标读者群体的期待"
}}
"""
            
            response = self.llm_service.generate(prompt)
            
            # 尝试解析JSON响应
            try:
                reader_data = json.loads(response)
                return reader_data
            except json.JSONDecodeError:
                # 如果解析失败，返回原始响应
                return {
                    "reader_profile": reader_type,
                    "overall_rating": 3.0,
                    "first_impression": "Analysis parsing failed",
                    "emotional_response": {
                        "excitement": 0.5,
                        "curiosity": 0.5,
                        "satisfaction": 0.5,
                        "confusion": 0.5,
                        "boredom": 0.5
                    },
                    "highlights": [],
                    "concerns": ["Unable to parse reader feedback"],
                    "character_reactions": {
                        "favorite_character": "unknown",
                        "character_feedback": "parsing failed"
                    },
                    "plot_expectations": [],
                    "reading_experience": {
                        "pacing": "unknown",
                        "engagement_level": "unknown",
                        "difficulty": "unknown",
                        "enjoyment": "unknown"
                    },
                    "continuation_likelihood": 0.5,
                    "recommendation_score": 0.5,
                    "detailed_feedback": f"Failed to parse reader simulation: {response}",
                    "target_audience_match": "unknown",
                    "parsing_error": True
                }
                
        except Exception as e:
            return {
                "reader_profile": reader_type,
                "overall_rating": 0.0,
                "first_impression": f"Error in reader simulation: {str(e)}",
                "emotional_response": {
                    "excitement": 0.0,
                    "curiosity": 0.0,
                    "satisfaction": 0.0,
                    "confusion": 1.0,
                    "boredom": 1.0
                },
                "highlights": [],
                "concerns": [f"Simulated reader error: {str(e)}"],
                "character_reactions": {
                    "favorite_character": "error",
                    "character_feedback": "error in analysis"
                },
                "plot_expectations": [],
                "reading_experience": {
                    "pacing": "error",
                    "engagement_level": "error",
                    "difficulty": "error",
                    "enjoyment": "error"
                },
                "continuation_likelihood": 0.0,
                "recommendation_score": 0.0,
                "detailed_feedback": f"Simulated reader analysis error: {str(e)}",
                "target_audience_match": "error",
                "error": str(e)
            }