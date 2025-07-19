from typing import Dict, Any, List
from .base import BaseAgent
from ...services.llm_service import LLMService
import json


class VoiceAgent(BaseAgent):
    """
    声音风格代理，分析和维护角色的声音一致性
    """
    
    def __init__(self, llm_service: LLMService):
        super().__init__(llm_service)
        self.name = "VoiceAgent"
    
    def execute(self, chapter, *args, **kwargs) -> Dict[str, Any]:
        """
        分析章节中角色的声音风格
        
        Args:
            chapter: 章节对象，包含content属性
            
        Returns:
            声音风格分析信息
        """
        try:
            content = getattr(chapter, 'content', str(chapter))
            
            prompt = f"""
请分析以下章节内容中各个角色的声音风格，包括：

1. 对话风格（正式/非正式、幽默/严肃等）
2. 语言习惯（口头禅、特殊用词等）
3. 情感表达方式
4. 思维模式体现
5. 角色独特的表达特征

章节内容：
{content}

请返回JSON格式的声音分析：
{{
    "character_voices": [
        {{
            "character_name": "角色名",
            "dialogue_style": "对话风格描述",
            "language_patterns": ["语言模式1", "语言模式2"],
            "emotional_expression": "情感表达特点",
            "unique_traits": ["独特特征1", "独特特征2"],
            "consistency_score": 0.8,
            "notes": "关于该角色声音的注释"
        }}
    ],
    "narrative_voice": {{
        "style": "叙述风格",
        "tone": "语调",
        "perspective": "视角",
        "consistency": "一致性评价"
    }},
    "voice_consistency": {{
        "overall_score": 0.8,
        "issues": ["发现的问题"],
        "recommendations": ["改进建议"]
    }},
    "style_notes": "整体风格分析和建议"
}}
"""
            
            response = self.llm_service.generate(prompt)
            
            # 尝试解析JSON响应
            try:
                voice_data = json.loads(response)
                return voice_data
            except json.JSONDecodeError:
                # 如果解析失败，返回原始响应
                return {
                    "character_voices": [],
                    "narrative_voice": {
                        "style": "unknown",
                        "tone": "unknown",
                        "perspective": "unknown",
                        "consistency": "analysis failed"
                    },
                    "voice_consistency": {
                        "overall_score": 0.0,
                        "issues": ["Voice analysis parsing failed"],
                        "recommendations": ["Review chapter content"]
                    },
                    "style_notes": f"Failed to parse voice analysis: {response}",
                    "parsing_error": True
                }
                
        except Exception as e:
            return {
                "character_voices": [],
                "narrative_voice": {
                    "style": "error",
                    "tone": "error",
                    "perspective": "error",
                    "consistency": f"error: {str(e)}"
                },
                "voice_consistency": {
                    "overall_score": 0.0,
                    "issues": [f"Voice agent error: {str(e)}"],
                    "recommendations": ["Check chapter content and try again"]
                },
                "style_notes": f"Voice analysis error: {str(e)}",
                "error": str(e)
            }