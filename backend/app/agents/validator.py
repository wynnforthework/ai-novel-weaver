"""
校验类代理模块
负责内容质量校验和一致性检查
"""
from typing import Dict, Any, Optional, List
from .base import BaseAgent, AgentResult, AgentContext, AgentType, ValidationResult
from ..services.llm_service import LLMService
import logging

logger = logging.getLogger(__name__)

class GenericValidatorAgent(BaseAgent):
    """通用内容校验代理"""
    
    def __init__(self, llm_service: LLMService):
        super().__init__(
            agent_type=AgentType.VALIDATOR,
            name="GenericValidatorAgent"
        )
        self.llm_service = llm_service
    
    async def execute(self, context: AgentContext, **kwargs) -> AgentResult:
        """执行通用内容校验"""
        try:
            # 从上下文获取信息
            additional_context = context.additional_context or {}
            content_to_validate = additional_context.get('content_to_validate', '')
            validation_criteria = additional_context.get('validation_criteria', [])
            quality_standards = additional_context.get('quality_standards', {})
            
            if not content_to_validate:
                raise ValueError("缺少待校验内容")
            
            # 构建校验提示词
            prompt = self._build_validation_prompt(
                content_to_validate, validation_criteria, quality_standards
            )
            
            # 执行校验
            response = self.llm_service.generate_text(prompt)
            
            # 处理校验结果
            validation_data = self._process_validation_response(response)
            
            return AgentResult(
                success=True,
                content=validation_data,
                feedback="通用内容校验完成",
                validation_result=validation_data.get('validation_result', ValidationResult.PASS),
                score=validation_data.get('score', 0.0)
            )
            
        except Exception as e:
            logger.error(f"GenericValidatorAgent执行失败: {str(e)}")
            return AgentResult(
                success=False,
                content=None,
                feedback=f"通用内容校验失败: {str(e)}",
                validation_result=ValidationResult.FAIL
            )
    
    def _build_validation_prompt(self, content: str, criteria: List, standards: Dict) -> str:
        """构建校验提示词"""
        prompt = f"""
作为专业的内容质量评估师，请对以下内容进行全面校验。

待校验内容：
{content}

校验标准：
{self._format_validation_criteria(criteria)}

质量要求：
{self._format_quality_standards(standards)}

请从以下维度进行评估：
1. 内容质量（文字表达、语言流畅性）
2. 逻辑连贯性（情节发展是否合理）
3. 结构完整性（是否有明显缺失或冗余）
4. 风格一致性（是否符合既定风格）
5. 技术规范（格式、标点、错别字等）

请以JSON格式返回评估结果：
{{
    "validation_result": "pass/fail/needs_improvement",
    "score": 0.0-1.0,
    "issues": [
        {{
            "type": "问题类型",
            "severity": "low/medium/high",
            "description": "问题描述",
            "suggestion": "改进建议"
        }}
    ],
    "strengths": ["优点1", "优点2"],
    "overall_feedback": "整体评价",
    "improvement_priority": ["需要优先改进的方面"]
}}
"""
        return prompt
    
    def _format_validation_criteria(self, criteria: List) -> str:
        """格式化校验标准"""
        if not criteria:
            return "使用默认校验标准"
        return "\n".join(f"- {criterion}" for criterion in criteria)
    
    def _format_quality_standards(self, standards: Dict) -> str:
        """格式化质量要求"""
        if not standards:
            return "使用默认质量要求"
        
        formatted = []
        for key, value in standards.items():
            formatted.append(f"- {key}: {value}")
        return "\n".join(formatted)
    
    def _process_validation_response(self, response: str) -> Dict[str, Any]:
        """处理校验响应"""
        try:
            from ..utils.json_utils import extract_json_from_string
            validation_data = extract_json_from_string(response)
            
            if not validation_data:
                raise ValueError("无法解析校验结果")
            
            # 转换validation_result为枚举
            result_str = validation_data.get('validation_result', 'pass')
            if result_str == 'pass':
                validation_data['validation_result'] = ValidationResult.PASS
            elif result_str == 'fail':
                validation_data['validation_result'] = ValidationResult.FAIL
            else:
                validation_data['validation_result'] = ValidationResult.NEEDS_IMPROVEMENT
            
            # 确保score在0-1范围内
            score = validation_data.get('score', 0.0)
            validation_data['score'] = max(0.0, min(1.0, float(score)))
            
            return validation_data
            
        except Exception as e:
            logger.error(f"解析校验响应失败: {str(e)}")
            return {
                'validation_result': ValidationResult.FAIL,
                'score': 0.0,
                'issues': [{'type': 'system', 'severity': 'high', 'description': '校验系统错误', 'suggestion': '请重新校验'}],
                'strengths': [],
                'overall_feedback': '校验过程中发生错误',
                'improvement_priority': ['系统错误修复']
            }


class WorldConsistencyValidatorAgent(BaseAgent):
    """世界观一致性校验代理"""
    
    def __init__(self, llm_service: LLMService):
        super().__init__(
            agent_type=AgentType.VALIDATOR,
            name="WorldConsistencyValidatorAgent"
        )
        self.llm_service = llm_service
    
    async def execute(self, context: AgentContext, **kwargs) -> AgentResult:
        """执行世界观一致性校验"""
        try:
            # 从上下文获取信息
            additional_context = context.additional_context or {}
            content_to_validate = additional_context.get('content_to_validate', '')
            world_state = additional_context.get('world_state', {})
            established_rules = additional_context.get('established_rules', [])
            
            if not content_to_validate:
                raise ValueError("缺少待校验内容")
            
            # 构建世界观校验提示词
            prompt = self._build_world_consistency_prompt(
                content_to_validate, world_state, established_rules
            )
            
            # 执行校验
            response = self.llm_service.generate_text(prompt)
            
            # 处理校验结果
            validation_data = self._process_world_validation_response(response)
            
            return AgentResult(
                success=True,
                content=validation_data,
                feedback="世界观一致性校验完成",
                validation_result=validation_data.get('validation_result', ValidationResult.PASS),
                score=validation_data.get('score', 0.0)
            )
            
        except Exception as e:
            logger.error(f"WorldConsistencyValidatorAgent执行失败: {str(e)}")
            return AgentResult(
                success=False,
                content=None,
                feedback=f"世界观一致性校验失败: {str(e)}",
                validation_result=ValidationResult.FAIL
            )
    
    def _build_world_consistency_prompt(self, content: str, world_state: Dict, rules: List) -> str:
        """构建世界观一致性校验提示词"""
        prompt = f"""
作为世界观一致性专家，请检查以下内容是否与已建立的世界观设定保持一致。

待校验内容：
{content}

已建立的世界观状态：
{self._format_world_state(world_state)}

既定规则和设定：
{self._format_established_rules(rules)}

请重点检查以下方面：
1. 物理规则一致性（重力、时间、空间等）
2. 魔法/科技体系一致性（能力、限制、原理等）
3. 社会制度一致性（政治、经济、文化等）
4. 地理环境一致性（地形、气候、生物等）
5. 历史时间线一致性（事件顺序、因果关系等）

请以JSON格式返回检查结果：
{{
    "validation_result": "pass/fail/needs_improvement",
    "score": 0.0-1.0,
    "consistency_issues": [
        {{
            "category": "物理规则/魔法体系/社会制度/地理环境/历史时间线",
            "severity": "low/medium/high",
            "description": "不一致的具体描述",
            "conflict_with": "与哪个既定设定冲突",
            "suggestion": "修正建议"
        }}
    ],
    "confirmed_elements": ["确认符合设定的元素"],
    "new_world_elements": ["新引入的世界观元素"],
    "overall_assessment": "整体一致性评价"
}}
"""
        return prompt
    
    def _format_world_state(self, world_state: Dict) -> str:
        """格式化世界观状态"""
        if not world_state:
            return "暂无世界观状态信息"
        
        formatted = []
        for category, details in world_state.items():
            formatted.append(f"【{category}】")
            if isinstance(details, dict):
                for key, value in details.items():
                    formatted.append(f"  - {key}: {value}")
            else:
                formatted.append(f"  - {details}")
        
        return "\n".join(formatted)
    
    def _format_established_rules(self, rules: List) -> str:
        """格式化既定规则"""
        if not rules:
            return "暂无既定规则"
        return "\n".join(f"- {rule}" for rule in rules)
    
    def _process_world_validation_response(self, response: str) -> Dict[str, Any]:
        """处理世界观校验响应"""
        try:
            from ..utils.json_utils import extract_json_from_string
            validation_data = extract_json_from_string(response)
            
            if not validation_data:
                raise ValueError("无法解析世界观校验结果")
            
            # 转换validation_result为枚举
            result_str = validation_data.get('validation_result', 'pass')
            if result_str == 'pass':
                validation_data['validation_result'] = ValidationResult.PASS
            elif result_str == 'fail':
                validation_data['validation_result'] = ValidationResult.FAIL
            else:
                validation_data['validation_result'] = ValidationResult.NEEDS_IMPROVEMENT
            
            # 确保score在0-1范围内
            score = validation_data.get('score', 0.0)
            validation_data['score'] = max(0.0, min(1.0, float(score)))
            
            return validation_data
            
        except Exception as e:
            logger.error(f"解析世界观校验响应失败: {str(e)}")
            return {
                'validation_result': ValidationResult.FAIL,
                'score': 0.0,
                'consistency_issues': [{'category': 'system', 'severity': 'high', 'description': '校验系统错误', 'conflict_with': '系统', 'suggestion': '重新校验'}],
                'confirmed_elements': [],
                'new_world_elements': [],
                'overall_assessment': '世界观校验过程中发生错误'
            }


class VoiceConsistencyValidatorAgent(BaseAgent):
    """角色声音一致性校验代理"""
    
    def __init__(self, llm_service: LLMService):
        super().__init__(
            agent_type=AgentType.VALIDATOR,
            name="VoiceConsistencyValidatorAgent"
        )
        self.llm_service = llm_service
    
    async def execute(self, context: AgentContext, **kwargs) -> AgentResult:
        """执行角色声音一致性校验"""
        try:
            # 从上下文获取信息
            additional_context = context.additional_context or {}
            content_to_validate = additional_context.get('content_to_validate', '')
            character_profiles = additional_context.get('character_profiles', {})
            previous_dialogues = additional_context.get('previous_dialogues', [])
            
            if not content_to_validate:
                raise ValueError("缺少待校验内容")
            
            # 构建角色声音校验提示词
            prompt = self._build_voice_consistency_prompt(
                content_to_validate, character_profiles, previous_dialogues
            )
            
            # 执行校验
            response = self.llm_service.generate_text(prompt)
            
            # 处理校验结果
            validation_data = self._process_voice_validation_response(response)
            
            return AgentResult(
                success=True,
                content=validation_data,
                feedback="角色声音一致性校验完成",
                validation_result=validation_data.get('validation_result', ValidationResult.PASS),
                score=validation_data.get('score', 0.0)
            )
            
        except Exception as e:
            logger.error(f"VoiceConsistencyValidatorAgent执行失败: {str(e)}")
            return AgentResult(
                success=False,
                content=None,
                feedback=f"角色声音一致性校验失败: {str(e)}",
                validation_result=ValidationResult.FAIL
            )
    
    def _build_voice_consistency_prompt(self, content: str, profiles: Dict, previous_dialogues: List) -> str:
        """构建角色声音一致性校验提示词"""
        prompt = f"""
作为角色声音一致性专家，请检查以下内容中的角色对话和行为是否与其既定人设保持一致。

待校验内容：
{content}

角色档案：
{self._format_character_profiles(profiles)}

历史对话样本：
{self._format_previous_dialogues(previous_dialogues)}

请重点检查以下方面：
1. 语言风格一致性（用词习惯、语气、句式等）
2. 性格表现一致性（行为模式、情绪反应等）
3. 知识背景一致性（专业术语、文化背景等）
4. 价值观一致性（道德观念、处事原则等）
5. 成长轨迹一致性（能力发展、心理变化等）

请以JSON格式返回检查结果：
{{
    "validation_result": "pass/fail/needs_improvement",
    "score": 0.0-1.0,
    "character_analysis": {{
        "角色名": {{
            "voice_consistency": "high/medium/low",
            "issues": [
                {{
                    "type": "语言风格/性格表现/知识背景/价值观/成长轨迹",
                    "severity": "low/medium/high",
                    "description": "不一致的具体描述",
                    "expected": "期望的表现",
                    "actual": "实际的表现",
                    "suggestion": "修正建议"
                }}
            ],
            "strengths": ["符合人设的表现"]
        }}
    }},
    "overall_assessment": "整体角色声音一致性评价",
    "dialogue_quality": "对话质量评估"
}}
"""
        return prompt
    
    def _format_character_profiles(self, profiles: Dict) -> str:
        """格式化角色档案"""
        if not profiles:
            return "暂无角色档案信息"
        
        formatted = []
        for character_name, profile in profiles.items():
            formatted.append(f"【{character_name}】")
            if isinstance(profile, dict):
                for key, value in profile.items():
                    formatted.append(f"  - {key}: {value}")
            else:
                formatted.append(f"  - {profile}")
        
        return "\n".join(formatted)
    
    def _format_previous_dialogues(self, dialogues: List) -> str:
        """格式化历史对话"""
        if not dialogues:
            return "暂无历史对话样本"
        
        formatted = []
        for i, dialogue in enumerate(dialogues[-5:], 1):  # 只显示最近5个对话样本
            formatted.append(f"样本{i}: {dialogue}")
        
        return "\n".join(formatted)
    
    def _process_voice_validation_response(self, response: str) -> Dict[str, Any]:
        """处理角色声音校验响应"""
        try:
            from ..utils.json_utils import extract_json_from_string
            validation_data = extract_json_from_string(response)
            
            if not validation_data:
                raise ValueError("无法解析角色声音校验结果")
            
            # 转换validation_result为枚举
            result_str = validation_data.get('validation_result', 'pass')
            if result_str == 'pass':
                validation_data['validation_result'] = ValidationResult.PASS
            elif result_str == 'fail':
                validation_data['validation_result'] = ValidationResult.FAIL
            else:
                validation_data['validation_result'] = ValidationResult.NEEDS_IMPROVEMENT
            
            # 确保score在0-1范围内
            score = validation_data.get('score', 0.0)
            validation_data['score'] = max(0.0, min(1.0, float(score)))
            
            return validation_data
            
        except Exception as e:
            logger.error(f"解析角色声音校验响应失败: {str(e)}")
            return {
                'validation_result': ValidationResult.FAIL,
                'score': 0.0,
                'character_analysis': {},
                'overall_assessment': '角色声音校验过程中发生错误',
                'dialogue_quality': '无法评估'
            }


class LogicValidatorAgent(BaseAgent):
    """逻辑一致性校验代理"""
    
    def __init__(self, llm_service: LLMService):
        super().__init__(
            agent_type=AgentType.VALIDATOR,
            name="LogicValidatorAgent"
        )
        self.llm_service = llm_service
    
    async def execute(self, context: AgentContext, **kwargs) -> AgentResult:
        """执行逻辑一致性校验"""
        try:
            # 从上下文获取信息
            additional_context = context.additional_context or {}
            content_to_validate = additional_context.get('content_to_validate', '')
            plot_context = additional_context.get('plot_context', {})
            timeline = additional_context.get('timeline', [])
            
            if not content_to_validate:
                raise ValueError("缺少待校验内容")
            
            # 构建逻辑校验提示词
            prompt = self._build_logic_validation_prompt(
                content_to_validate, plot_context, timeline
            )
            
            # 执行校验
            response = self.llm_service.generate_text(prompt)
            
            # 处理校验结果
            validation_data = self._process_logic_validation_response(response)
            
            return AgentResult(
                success=True,
                content=validation_data,
                feedback="逻辑一致性校验完成",
                validation_result=validation_data.get('validation_result', ValidationResult.PASS),
                score=validation_data.get('score', 0.0)
            )
            
        except Exception as e:
            logger.error(f"LogicValidatorAgent执行失败: {str(e)}")
            return AgentResult(
                success=False,
                content=None,
                feedback=f"逻辑一致性校验失败: {str(e)}",
                validation_result=ValidationResult.FAIL
            )
    
    def _build_logic_validation_prompt(self, content: str, plot_context: Dict, timeline: List) -> str:
        """构建逻辑校验提示词"""
        prompt = f"""
作为逻辑一致性专家，请检查以下内容的逻辑合理性和因果关系。

待校验内容：
{content}

情节背景：
{self._format_plot_context(plot_context)}

时间线：
{self._format_timeline(timeline)}

请重点检查以下方面：
1. 因果关系逻辑（原因和结果是否合理）
2. 时间顺序逻辑（事件发生的先后顺序）
3. 空间位置逻辑（人物移动和位置变化）
4. 动机行为逻辑（角色行为是否符合动机）
5. 能力限制逻辑（角色能力是否被合理使用）

请以JSON格式返回检查结果：
{{
    "validation_result": "pass/fail/needs_improvement",
    "score": 0.0-1.0,
    "logic_issues": [
        {{
            "category": "因果关系/时间顺序/空间位置/动机行为/能力限制",
            "severity": "low/medium/high",
            "description": "逻辑问题的具体描述",
            "location": "问题出现的位置",
            "reasoning": "为什么这是逻辑问题",
            "suggestion": "修正建议"
        }}
    ],
    "logical_strengths": ["逻辑合理的方面"],
    "plot_holes": ["发现的情节漏洞"],
    "consistency_score": {{
        "causality": 0.0-1.0,
        "temporal": 0.0-1.0,
        "spatial": 0.0-1.0,
        "behavioral": 0.0-1.0,
        "capability": 0.0-1.0
    }},
    "overall_assessment": "整体逻辑一致性评价"
}}
"""
        return prompt
    
    def _format_plot_context(self, plot_context: Dict) -> str:
        """格式化情节背景"""
        if not plot_context:
            return "暂无情节背景信息"
        
        formatted = []
        for key, value in plot_context.items():
            formatted.append(f"- {key}: {value}")
        
        return "\n".join(formatted)
    
    def _format_timeline(self, timeline: List) -> str:
        """格式化时间线"""
        if not timeline:
            return "暂无时间线信息"
        
        formatted = []
        for i, event in enumerate(timeline, 1):
            formatted.append(f"{i}. {event}")
        
        return "\n".join(formatted)
    
    def _process_logic_validation_response(self, response: str) -> Dict[str, Any]:
        """处理逻辑校验响应"""
        try:
            from ..utils.json_utils import extract_json_from_string
            validation_data = extract_json_from_string(response)
            
            if not validation_data:
                raise ValueError("无法解析逻辑校验结果")
            
            # 转换validation_result为枚举
            result_str = validation_data.get('validation_result', 'pass')
            if result_str == 'pass':
                validation_data['validation_result'] = ValidationResult.PASS
            elif result_str == 'fail':
                validation_data['validation_result'] = ValidationResult.FAIL
            else:
                validation_data['validation_result'] = ValidationResult.NEEDS_IMPROVEMENT
            
            # 确保score在0-1范围内
            score = validation_data.get('score', 0.0)
            validation_data['score'] = max(0.0, min(1.0, float(score)))
            
            # 确保consistency_score中的所有值都在0-1范围内
            consistency_score = validation_data.get('consistency_score', {})
            for key, value in consistency_score.items():
                consistency_score[key] = max(0.0, min(1.0, float(value)))
            
            return validation_data
            
        except Exception as e:
            logger.error(f"解析逻辑校验响应失败: {str(e)}")
            return {
                'validation_result': ValidationResult.FAIL,
                'score': 0.0,
                'logic_issues': [{'category': 'system', 'severity': 'high', 'description': '校验系统错误', 'location': '系统', 'reasoning': '系统错误', 'suggestion': '重新校验'}],
                'logical_strengths': [],
                'plot_holes': ['系统校验错误'],
                'consistency_score': {
                    'causality': 0.0,
                    'temporal': 0.0,
                    'spatial': 0.0,
                    'behavioral': 0.0,
                    'capability': 0.0
                },
                'overall_assessment': '逻辑校验过程中发生错误'
            } 