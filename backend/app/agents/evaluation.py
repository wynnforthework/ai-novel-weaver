"""
评估类代理模块
负责内容质量评估和读者体验分析
"""
from typing import Dict, Any, Optional, List
from .base import BaseAgent, AgentResult, AgentContext, AgentType
from ..services.llm_service import LLMService
import logging

logger = logging.getLogger(__name__)

class ReaderEngagementAgent(BaseAgent):
    """读者参与度评估代理"""
    
    def __init__(self, llm_service: LLMService):
        super().__init__(
            agent_type=AgentType.EVALUATION,
            name="ReaderEngagementAgent"
        )
        self.llm_service = llm_service
    
    async def execute(self, context: AgentContext, **kwargs) -> AgentResult:
        """评估读者参与度"""
        try:
            # 从上下文获取信息
            additional_context = context.additional_context or {}
            content_to_evaluate = additional_context.get('content_to_evaluate', '')
            target_audience = additional_context.get('target_audience', 'general')
            genre = additional_context.get('genre', 'general')
            
            if not content_to_evaluate:
                raise ValueError("缺少待评估内容")
            
            # 构建评估提示词
            prompt = self._build_engagement_prompt(content_to_evaluate, target_audience, genre)
            
            # 执行评估
            response = self.llm_service.generate_text(prompt)
            
            # 处理评估结果
            evaluation_data = self._process_engagement_response(response)
            
            return AgentResult(
                success=True,
                content=evaluation_data,
                feedback="读者参与度评估完成",
                score=evaluation_data.get('overall_engagement_score', 0.0)
            )
            
        except Exception as e:
            logger.error(f"ReaderEngagementAgent执行失败: {str(e)}")
            return AgentResult(
                success=False,
                content=None,
                feedback=f"读者参与度评估失败: {str(e)}"
            )
    
    def _build_engagement_prompt(self, content: str, target_audience: str, genre: str) -> str:
        """构建参与度评估提示词"""
        prompt = f"""
作为读者参与度评估专家，请分析以下内容的读者参与度。

目标读者群体：{target_audience}
作品类型：{genre}

待评估内容：
{content}

请从以下维度评估读者参与度：
1. 开篇吸引力（能否立即抓住读者注意力）
2. 悬念设置（是否有效创造悬念和期待）
3. 情感共鸣（是否能引起读者情感反应）
4. 节奏控制（节奏是否符合读者期待）
5. 沉浸感（是否能让读者沉浸其中）
6. 追读意愿（是否激发读者继续阅读的欲望）

请以JSON格式返回评估结果：
{{
    "engagement_scores": {{
        "opening_appeal": 0.0-1.0,
        "suspense_creation": 0.0-1.0,
        "emotional_resonance": 0.0-1.0,
        "pacing_control": 0.0-1.0,
        "immersion_level": 0.0-1.0,
        "reading_motivation": 0.0-1.0
    }},
    "overall_engagement_score": 0.0-1.0,
    "engagement_strengths": ["参与度优势"],
    "engagement_weaknesses": ["参与度不足"],
    "audience_appeal": {{
        "target_match": 0.0-1.0,
        "broad_appeal": 0.0-1.0,
        "genre_expectations": 0.0-1.0
    }},
    "improvement_suggestions": [
        {{
            "aspect": "改进方面",
            "current_issue": "当前问题",
            "suggestion": "具体建议",
            "priority": "high/medium/low"
        }}
    ],
    "predicted_reader_reactions": {{
        "positive_reactions": ["积极反应"],
        "negative_reactions": ["消极反应"],
        "neutral_reactions": ["中性反应"]
    }},
    "engagement_assessment": "整体参与度评估"
}}
"""
        return prompt
    
    def _process_engagement_response(self, response: str) -> Dict[str, Any]:
        """处理参与度评估响应"""
        try:
            from ..utils.json_utils import extract_json_from_string
            engagement_data = extract_json_from_string(response)
            
            if not engagement_data:
                raise ValueError("无法解析参与度评估结果")
            
            # 确保所有分数在0-1范围内
            engagement_scores = engagement_data.get('engagement_scores', {})
            for key, value in engagement_scores.items():
                engagement_scores[key] = max(0.0, min(1.0, float(value)))
            
            overall_score = engagement_data.get('overall_engagement_score', 0.0)
            engagement_data['overall_engagement_score'] = max(0.0, min(1.0, float(overall_score)))
            
            # 确保audience_appeal分数在0-1范围内
            audience_appeal = engagement_data.get('audience_appeal', {})
            for key, value in audience_appeal.items():
                audience_appeal[key] = max(0.0, min(1.0, float(value)))
            
            return engagement_data
            
        except Exception as e:
            logger.error(f"解析参与度评估响应失败: {str(e)}")
            return {
                'engagement_scores': {
                    'opening_appeal': 0.0,
                    'suspense_creation': 0.0,
                    'emotional_resonance': 0.0,
                    'pacing_control': 0.0,
                    'immersion_level': 0.0,
                    'reading_motivation': 0.0
                },
                'overall_engagement_score': 0.0,
                'engagement_strengths': [],
                'engagement_weaknesses': ['评估过程中发生错误'],
                'audience_appeal': {
                    'target_match': 0.0,
                    'broad_appeal': 0.0,
                    'genre_expectations': 0.0
                },
                'improvement_suggestions': [{'aspect': 'system', 'current_issue': '系统错误', 'suggestion': '重新评估', 'priority': 'high'}],
                'predicted_reader_reactions': {
                    'positive_reactions': [],
                    'negative_reactions': ['评估失败'],
                    'neutral_reactions': []
                },
                'engagement_assessment': '参与度评估过程中发生错误'
            }


class StyleMonitorAgent(BaseAgent):
    """风格监控代理"""
    
    def __init__(self, llm_service: LLMService):
        super().__init__(
            agent_type=AgentType.EVALUATION,
            name="StyleMonitorAgent"
        )
        self.llm_service = llm_service
    
    async def execute(self, context: AgentContext, **kwargs) -> AgentResult:
        """监控写作风格"""
        try:
            # 从上下文获取信息
            additional_context = context.additional_context or {}
            content_to_evaluate = additional_context.get('content_to_evaluate', '')
            target_style = additional_context.get('target_style', {})
            reference_samples = additional_context.get('reference_samples', [])
            
            if not content_to_evaluate:
                raise ValueError("缺少待评估内容")
            
            # 构建风格监控提示词
            prompt = self._build_style_prompt(content_to_evaluate, target_style, reference_samples)
            
            # 执行监控
            response = self.llm_service.generate_text(prompt)
            
            # 处理监控结果
            style_data = self._process_style_response(response)
            
            return AgentResult(
                success=True,
                content=style_data,
                feedback="写作风格监控完成",
                score=style_data.get('overall_style_score', 0.0)
            )
            
        except Exception as e:
            logger.error(f"StyleMonitorAgent执行失败: {str(e)}")
            return AgentResult(
                success=False,
                content=None,
                feedback=f"写作风格监控失败: {str(e)}"
            )
    
    def _build_style_prompt(self, content: str, target_style: Dict, reference_samples: List) -> str:
        """构建风格监控提示词"""
        prompt = f"""
作为写作风格监控专家，请分析以下内容的写作风格并与目标风格进行对比。

目标风格要求：
{self._format_target_style(target_style)}

参考样本：
{self._format_reference_samples(reference_samples)}

待评估内容：
{content}

请从以下维度分析写作风格：
1. 语言风格（正式/非正式、现代/古典等）
2. 叙述视角（第一人称/第三人称等）
3. 句式结构（简单/复杂、长短句分布等）
4. 词汇选择（雅俗程度、专业术语使用等）
5. 修辞手法（比喻、拟人、排比等）
6. 情感色彩（客观/主观、冷静/激情等）
7. 节奏韵律（快慢变化、停顿处理等）

请以JSON格式返回分析结果：
{{
    "style_analysis": {{
        "language_style": {{
            "formality": "formal/informal/mixed",
            "era": "modern/classical/mixed",
            "consistency": 0.0-1.0
        }},
        "narrative_perspective": {{
            "type": "first/second/third/mixed",
            "consistency": 0.0-1.0,
            "effectiveness": 0.0-1.0
        }},
        "sentence_structure": {{
            "complexity": "simple/complex/varied",
            "length_distribution": "short/medium/long/balanced",
            "variety_score": 0.0-1.0
        }},
        "vocabulary": {{
            "sophistication": 0.0-1.0,
            "appropriateness": 0.0-1.0,
            "consistency": 0.0-1.0
        }},
        "rhetorical_devices": {{
            "usage_frequency": "high/medium/low",
            "effectiveness": 0.0-1.0,
            "variety": ["使用的修辞手法"]
        }},
        "emotional_tone": {{
            "objectivity": 0.0-1.0,
            "intensity": 0.0-1.0,
            "consistency": 0.0-1.0
        }},
        "rhythm": {{
            "pacing": "fast/medium/slow/varied",
            "flow": 0.0-1.0,
            "musicality": 0.0-1.0
        }}
    }},
    "target_alignment": {{
        "overall_match": 0.0-1.0,
        "aligned_aspects": ["符合目标的方面"],
        "misaligned_aspects": ["不符合目标的方面"]
    }},
    "style_strengths": ["风格优势"],
    "style_weaknesses": ["风格不足"],
    "improvement_recommendations": [
        {{
            "aspect": "改进方面",
            "current_state": "当前状态",
            "target_state": "目标状态",
            "specific_actions": ["具体行动"]
        }}
    ],
    "overall_style_score": 0.0-1.0,
    "style_assessment": "整体风格评估"
}}
"""
        return prompt
    
    def _format_target_style(self, target_style: Dict) -> str:
        """格式化目标风格"""
        if not target_style:
            return "无特定风格要求"
        
        formatted = []
        for key, value in target_style.items():
            formatted.append(f"- {key}: {value}")
        
        return "\n".join(formatted)
    
    def _format_reference_samples(self, samples: List) -> str:
        """格式化参考样本"""
        if not samples:
            return "无参考样本"
        
        formatted = []
        for i, sample in enumerate(samples[:3], 1):  # 只显示前3个样本
            formatted.append(f"样本{i}: {sample}")
        
        return "\n".join(formatted)
    
    def _process_style_response(self, response: str) -> Dict[str, Any]:
        """处理风格监控响应"""
        try:
            from ..utils.json_utils import extract_json_from_string
            style_data = extract_json_from_string(response)
            
            if not style_data:
                raise ValueError("无法解析风格监控结果")
            
            # 确保所有分数在0-1范围内
            style_analysis = style_data.get('style_analysis', {})
            for category, details in style_analysis.items():
                if isinstance(details, dict):
                    for key, value in details.items():
                        if isinstance(value, (int, float)):
                            details[key] = max(0.0, min(1.0, float(value)))
            
            # 确保target_alignment分数在0-1范围内
            target_alignment = style_data.get('target_alignment', {})
            overall_match = target_alignment.get('overall_match', 0.0)
            target_alignment['overall_match'] = max(0.0, min(1.0, float(overall_match)))
            
            # 确保overall_style_score在0-1范围内
            overall_score = style_data.get('overall_style_score', 0.0)
            style_data['overall_style_score'] = max(0.0, min(1.0, float(overall_score)))
            
            return style_data
            
        except Exception as e:
            logger.error(f"解析风格监控响应失败: {str(e)}")
            return {
                'style_analysis': {},
                'target_alignment': {
                    'overall_match': 0.0,
                    'aligned_aspects': [],
                    'misaligned_aspects': ['监控过程中发生错误']
                },
                'style_strengths': [],
                'style_weaknesses': ['监控过程中发生错误'],
                'improvement_recommendations': [{'aspect': 'system', 'current_state': '系统错误', 'target_state': '正常', 'specific_actions': ['重新监控']}],
                'overall_style_score': 0.0,
                'style_assessment': '风格监控过程中发生错误'
            }


class SimulatedReaderAgent(BaseAgent):
    """模拟读者代理"""
    
    def __init__(self, llm_service: LLMService):
        super().__init__(
            agent_type=AgentType.EVALUATION,
            name="SimulatedReaderAgent"
        )
        self.llm_service = llm_service
    
    async def execute(self, context: AgentContext, **kwargs) -> AgentResult:
        """模拟读者反应"""
        try:
            # 从上下文获取信息
            additional_context = context.additional_context or {}
            content_to_evaluate = additional_context.get('content_to_evaluate', '')
            reader_profile = additional_context.get('reader_profile', {})
            reading_context = additional_context.get('reading_context', {})
            
            if not content_to_evaluate:
                raise ValueError("缺少待评估内容")
            
            # 构建模拟读者提示词
            prompt = self._build_reader_prompt(content_to_evaluate, reader_profile, reading_context)
            
            # 执行模拟
            response = self.llm_service.generate_text(prompt)
            
            # 处理模拟结果
            reader_data = self._process_reader_response(response)
            
            return AgentResult(
                success=True,
                content=reader_data,
                feedback="模拟读者反应完成",
                score=reader_data.get('overall_satisfaction', 0.0)
            )
            
        except Exception as e:
            logger.error(f"SimulatedReaderAgent执行失败: {str(e)}")
            return AgentResult(
                success=False,
                content=None,
                feedback=f"模拟读者反应失败: {str(e)}"
            )
    
    def _build_reader_prompt(self, content: str, reader_profile: Dict, reading_context: Dict) -> str:
        """构建模拟读者提示词"""
        prompt = f"""
作为模拟读者，请根据以下读者档案和阅读情境，对内容进行真实的读者反应模拟。

读者档案：
{self._format_reader_profile(reader_profile)}

阅读情境：
{self._format_reading_context(reading_context)}

待评估内容：
{content}

请模拟真实读者的反应，包括：
1. 即时情感反应
2. 理解和困惑点
3. 兴趣和厌倦点
4. 预期和惊喜
5. 继续阅读的动机
6. 整体满意度

请以JSON格式返回模拟结果：
{{
    "reader_profile": {{
        "age_group": "读者年龄段",
        "reading_preferences": ["阅读偏好"],
        "experience_level": "阅读经验"
    }},
    "immediate_reactions": {{
        "first_impression": "第一印象",
        "emotional_response": "情感反应",
        "attention_level": 0.0-1.0,
        "confusion_points": ["困惑点"],
        "interest_peaks": ["兴趣高点"],
        "boredom_points": ["厌倦点"]
    }},
    "comprehension_analysis": {{
        "understanding_level": 0.0-1.0,
        "clear_elements": ["理解清晰的元素"],
        "unclear_elements": ["理解不清的元素"],
        "questions_raised": ["产生的疑问"]
    }},
    "engagement_tracking": {{
        "attention_curve": ["注意力变化"],
        "emotional_journey": ["情感历程"],
        "surprise_moments": ["惊喜时刻"],
        "disappointment_points": ["失望点"]
    }},
    "reading_motivation": {{
        "continue_reading": true/false,
        "motivation_level": 0.0-1.0,
        "driving_factors": ["驱动因素"],
        "deterring_factors": ["阻碍因素"]
    }},
    "feedback_and_suggestions": {{
        "positive_aspects": ["积极方面"],
        "negative_aspects": ["消极方面"],
        "improvement_suggestions": ["改进建议"],
        "personal_preferences": ["个人偏好相关反馈"]
    }},
    "overall_satisfaction": 0.0-1.0,
    "recommendation_likelihood": 0.0-1.0,
    "reader_comment": "读者评论"
}}
"""
        return prompt
    
    def _format_reader_profile(self, reader_profile: Dict) -> str:
        """格式化读者档案"""
        if not reader_profile:
            return "通用读者档案"
        
        formatted = []
        for key, value in reader_profile.items():
            formatted.append(f"- {key}: {value}")
        
        return "\n".join(formatted)
    
    def _format_reading_context(self, reading_context: Dict) -> str:
        """格式化阅读情境"""
        if not reading_context:
            return "标准阅读情境"
        
        formatted = []
        for key, value in reading_context.items():
            formatted.append(f"- {key}: {value}")
        
        return "\n".join(formatted)
    
    def _process_reader_response(self, response: str) -> Dict[str, Any]:
        """处理模拟读者响应"""
        try:
            from ..utils.json_utils import extract_json_from_string
            reader_data = extract_json_from_string(response)
            
            if not reader_data:
                raise ValueError("无法解析模拟读者结果")
            
            # 确保所有分数在0-1范围内
            immediate_reactions = reader_data.get('immediate_reactions', {})
            if 'attention_level' in immediate_reactions:
                immediate_reactions['attention_level'] = max(0.0, min(1.0, float(immediate_reactions['attention_level'])))
            
            comprehension_analysis = reader_data.get('comprehension_analysis', {})
            if 'understanding_level' in comprehension_analysis:
                comprehension_analysis['understanding_level'] = max(0.0, min(1.0, float(comprehension_analysis['understanding_level'])))
            
            reading_motivation = reader_data.get('reading_motivation', {})
            if 'motivation_level' in reading_motivation:
                reading_motivation['motivation_level'] = max(0.0, min(1.0, float(reading_motivation['motivation_level'])))
            
            # 确保整体满意度和推荐可能性在0-1范围内
            overall_satisfaction = reader_data.get('overall_satisfaction', 0.0)
            reader_data['overall_satisfaction'] = max(0.0, min(1.0, float(overall_satisfaction)))
            
            recommendation_likelihood = reader_data.get('recommendation_likelihood', 0.0)
            reader_data['recommendation_likelihood'] = max(0.0, min(1.0, float(recommendation_likelihood)))
            
            return reader_data
            
        except Exception as e:
            logger.error(f"解析模拟读者响应失败: {str(e)}")
            return {
                'reader_profile': {
                    'age_group': '未知',
                    'reading_preferences': [],
                    'experience_level': '未知'
                },
                'immediate_reactions': {
                    'first_impression': '模拟失败',
                    'emotional_response': '无反应',
                    'attention_level': 0.0,
                    'confusion_points': ['模拟过程中发生错误'],
                    'interest_peaks': [],
                    'boredom_points': ['整体内容']
                },
                'comprehension_analysis': {
                    'understanding_level': 0.0,
                    'clear_elements': [],
                    'unclear_elements': ['模拟失败'],
                    'questions_raised': ['为什么模拟失败？']
                },
                'engagement_tracking': {
                    'attention_curve': ['低'],
                    'emotional_journey': ['困惑'],
                    'surprise_moments': [],
                    'disappointment_points': ['模拟失败']
                },
                'reading_motivation': {
                    'continue_reading': False,
                    'motivation_level': 0.0,
                    'driving_factors': [],
                    'deterring_factors': ['模拟失败']
                },
                'feedback_and_suggestions': {
                    'positive_aspects': [],
                    'negative_aspects': ['模拟过程中发生错误'],
                    'improvement_suggestions': ['修复模拟系统'],
                    'personal_preferences': []
                },
                'overall_satisfaction': 0.0,
                'recommendation_likelihood': 0.0,
                'reader_comment': '模拟读者反应过程中发生错误'
            } 