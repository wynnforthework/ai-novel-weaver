from typing import Dict, Any, List
from .base import BaseAgent
from ...services.llm_service import LLMService
import json


class StyleMonitorAgent(BaseAgent):
    """
    风格监控代理，监控和维护写作风格的一致性
    """
    
    def __init__(self, llm_service: LLMService):
        super().__init__(llm_service)
        self.name = "StyleMonitorAgent"
    
    def execute(self, chapter_content, *args, **kwargs) -> Dict[str, Any]:
        """
        监控章节内容的写作风格
        
        Args:
            chapter_content: 章节内容
            
        Returns:
            风格分析结果
        """
        try:
            content = getattr(chapter_content, 'content', str(chapter_content))
            
            prompt = f"""
请分析以下章节内容的写作风格，包括：

1. 语言风格（正式/非正式、文学性/通俗性）
2. 句式结构（长短句比例、复杂度）
3. 词汇选择（高级词汇/日常词汇比例）
4. 修辞手法的使用
5. 描写风格（详细/简洁）
6. 对话风格
7. 叙述视角和语调

章节内容：
{content}

请返回JSON格式的风格分析：
{{
    "style_metrics": {{
        "formality_level": 0.7,
        "literary_quality": 0.8,
        "sentence_complexity": 0.6,
        "vocabulary_sophistication": 0.7,
        "descriptive_density": 0.8,
        "dialogue_naturalness": 0.8,
        "narrative_consistency": 0.9
    }},
    "style_characteristics": {{
        "dominant_style": "文学风格描述",
        "tone": "语调描述",
        "voice": "叙述声音特点",
        "register": "语域水平"
    }},
    "consistency_analysis": {{
        "internal_consistency": 0.8,
        "style_shifts": ["发现的风格变化"],
        "problematic_areas": ["需要注意的区域"]
    }},
    "rhetorical_devices": [
        {{
            "device": "修辞手法名称",
            "usage": "使用情况",
            "effectiveness": "效果评价"
        }}
    ],
    "recommendations": {{
        "maintain": ["应该保持的风格特点"],
        "improve": ["需要改进的方面"],
        "avoid": ["应该避免的问题"]
    }},
    "overall_assessment": "整体风格评价和建议"
}}
"""
            
            response = self.llm_service.generate(prompt)
            
            # 尝试解析JSON响应
            try:
                style_data = json.loads(response)
                return style_data
            except json.JSONDecodeError:
                # 如果解析失败，返回原始响应
                return {
                    "style_metrics": {
                        "formality_level": 0.5,
                        "literary_quality": 0.5,
                        "sentence_complexity": 0.5,
                        "vocabulary_sophistication": 0.5,
                        "descriptive_density": 0.5,
                        "dialogue_naturalness": 0.5,
                        "narrative_consistency": 0.5
                    },
                    "style_characteristics": {
                        "dominant_style": "unknown",
                        "tone": "unknown",
                        "voice": "unknown",
                        "register": "unknown"
                    },
                    "consistency_analysis": {
                        "internal_consistency": 0.5,
                        "style_shifts": ["Analysis parsing failed"],
                        "problematic_areas": ["Unable to analyze due to parsing error"]
                    },
                    "rhetorical_devices": [],
                    "recommendations": {
                        "maintain": [],
                        "improve": ["Fix analysis parsing"],
                        "avoid": ["Analysis errors"]
                    },
                    "overall_assessment": f"Style analysis parsing failed: {response}",
                    "parsing_error": True
                }
                
        except Exception as e:
            return {
                "style_metrics": {
                    "formality_level": 0.0,
                    "literary_quality": 0.0,
                    "sentence_complexity": 0.0,
                    "vocabulary_sophistication": 0.0,
                    "descriptive_density": 0.0,
                    "dialogue_naturalness": 0.0,
                    "narrative_consistency": 0.0
                },
                "style_characteristics": {
                    "dominant_style": "error",
                    "tone": "error",
                    "voice": "error",
                    "register": "error"
                },
                "consistency_analysis": {
                    "internal_consistency": 0.0,
                    "style_shifts": [f"Style analysis error: {str(e)}"],
                    "problematic_areas": ["Analysis failed"]
                },
                "rhetorical_devices": [],
                "recommendations": {
                    "maintain": [],
                    "improve": ["Fix analysis error"],
                    "avoid": ["System errors"]
                },
                "overall_assessment": f"Style monitoring error: {str(e)}",
                "error": str(e)
            }