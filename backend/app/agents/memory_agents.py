"""
记忆管理代理模块
负责维护和更新各种记忆层
"""
from typing import Dict, Any, Optional, List
from .base import BaseAgent, AgentResult, AgentContext, AgentType
from ..services.llm_service import LLMService
import logging

logger = logging.getLogger(__name__)

class WorldStateAgent(BaseAgent):
    """世界状态管理代理"""
    
    def __init__(self, llm_service: LLMService):
        super().__init__(
            agent_type=AgentType.MEMORY,
            name="WorldStateAgent"
        )
        self.llm_service = llm_service
    
    async def execute(self, context: AgentContext, **kwargs) -> AgentResult:
        """更新世界状态"""
        try:
            # 从上下文获取信息
            additional_context = context.additional_context or {}
            new_content = additional_context.get('new_content', '')
            current_world_state = additional_context.get('current_world_state', {})
            operation = additional_context.get('operation', 'update')  # update, query, validate
            
            if operation == 'update':
                result = await self._update_world_state(new_content, current_world_state)
            elif operation == 'query':
                query = additional_context.get('query', '')
                result = await self._query_world_state(query, current_world_state)
            elif operation == 'validate':
                content_to_validate = additional_context.get('content_to_validate', '')
                result = await self._validate_world_consistency(content_to_validate, current_world_state)
            else:
                raise ValueError(f"不支持的操作类型: {operation}")
            
            return AgentResult(
                success=True,
                content=result,
                feedback=f"世界状态{operation}操作完成"
            )
            
        except Exception as e:
            logger.error(f"WorldStateAgent执行失败: {str(e)}")
            return AgentResult(
                success=False,
                content=None,
                feedback=f"世界状态管理失败: {str(e)}"
            )
    
    async def _update_world_state(self, new_content: str, current_state: Dict) -> Dict[str, Any]:
        """更新世界状态"""
        prompt = f"""
作为世界状态管理专家，请分析以下新内容并更新世界状态。

当前世界状态：
{self._format_world_state(current_state)}

新内容：
{new_content}

请识别并提取以下类型的世界状态信息：
1. 地理位置变化（新地点、地形变化等）
2. 物理规则确认或修改（重力、时间、空间等）
3. 社会制度变化（政治、经济、文化等）
4. 技术/魔法体系更新（新能力、新限制等）
5. 重要物品状态（位置、所有权、状态等）
6. 环境变化（天气、季节、灾难等）

请以JSON格式返回更新后的世界状态：
{{
    "locations": {{
        "地点名": {{
            "description": "描述",
            "status": "当前状态",
            "changes": ["变化记录"]
        }}
    }},
    "physical_rules": {{
        "规则名": "规则描述"
    }},
    "social_systems": {{
        "制度名": "制度描述"
    }},
    "magic_tech_systems": {{
        "系统名": {{
            "description": "描述",
            "capabilities": ["能力列表"],
            "limitations": ["限制列表"]
        }}
    }},
    "important_items": {{
        "物品名": {{
            "location": "当前位置",
            "owner": "当前拥有者",
            "status": "当前状态"
        }}
    }},
    "environmental_factors": {{
        "因素名": "当前状态"
    }},
    "updates_summary": ["本次更新的主要变化"]
}}
"""
        
        response = self.llm_service.generate_text(prompt)
        return self._parse_world_state_response(response, current_state)
    
    async def _query_world_state(self, query: str, current_state: Dict) -> Dict[str, Any]:
        """查询世界状态"""
        prompt = f"""
作为世界状态查询专家，请根据查询请求从世界状态中提取相关信息。

查询请求：{query}

当前世界状态：
{self._format_world_state(current_state)}

请提供准确的查询结果，包括：
1. 直接相关的信息
2. 间接相关的背景信息
3. 可能的推论和暗示

请以JSON格式返回查询结果：
{{
    "query": "查询内容",
    "direct_results": ["直接相关的信息"],
    "related_context": ["相关背景信息"],
    "inferences": ["可能的推论"],
    "confidence": 0.0-1.0,
    "sources": ["信息来源"]
}}
"""
        
        response = self.llm_service.generate_text(prompt)
        return self._parse_query_response(response)
    
    async def _validate_world_consistency(self, content: str, current_state: Dict) -> Dict[str, Any]:
        """验证世界一致性"""
        prompt = f"""
作为世界一致性验证专家，请检查以下内容是否与当前世界状态一致。

待验证内容：
{content}

当前世界状态：
{self._format_world_state(current_state)}

请检查是否存在以下类型的不一致：
1. 地理位置矛盾
2. 物理规则冲突
3. 社会制度矛盾
4. 技术/魔法体系冲突
5. 物品状态矛盾
6. 环境因素冲突

请以JSON格式返回验证结果：
{{
    "is_consistent": true/false,
    "consistency_score": 0.0-1.0,
    "conflicts": [
        {{
            "type": "冲突类型",
            "description": "冲突描述",
            "severity": "low/medium/high",
            "suggestion": "修正建议"
        }}
    ],
    "confirmations": ["确认一致的方面"],
    "overall_assessment": "整体评估"
}}
"""
        
        response = self.llm_service.generate_text(prompt)
        return self._parse_validation_response(response)
    
    def _format_world_state(self, world_state: Dict) -> str:
        """格式化世界状态"""
        if not world_state:
            return "暂无世界状态信息"
        
        formatted = []
        for category, details in world_state.items():
            formatted.append(f"【{category}】")
            if isinstance(details, dict):
                for key, value in details.items():
                    formatted.append(f"  - {key}: {value}")
            elif isinstance(details, list):
                for item in details:
                    formatted.append(f"  - {item}")
            else:
                formatted.append(f"  - {details}")
        
        return "\n".join(formatted)
    
    def _parse_world_state_response(self, response: str, current_state: Dict) -> Dict[str, Any]:
        """解析世界状态更新响应"""
        try:
            from ..utils.json_utils import extract_json_from_string
            updated_state = extract_json_from_string(response)
            
            if not updated_state:
                return current_state
            
            # 合并当前状态和更新
            merged_state = current_state.copy()
            merged_state.update(updated_state)
            
            return merged_state
            
        except Exception as e:
            logger.error(f"解析世界状态响应失败: {str(e)}")
            return current_state
    
    def _parse_query_response(self, response: str) -> Dict[str, Any]:
        """解析查询响应"""
        try:
            from ..utils.json_utils import extract_json_from_string
            query_result = extract_json_from_string(response)
            
            if not query_result:
                return {
                    "query": "查询失败",
                    "direct_results": [],
                    "related_context": [],
                    "inferences": [],
                    "confidence": 0.0,
                    "sources": []
                }
            
            return query_result
            
        except Exception as e:
            logger.error(f"解析查询响应失败: {str(e)}")
            return {
                "query": "查询解析失败",
                "direct_results": [],
                "related_context": [],
                "inferences": [],
                "confidence": 0.0,
                "sources": []
            }
    
    def _parse_validation_response(self, response: str) -> Dict[str, Any]:
        """解析验证响应"""
        try:
            from ..utils.json_utils import extract_json_from_string
            validation_result = extract_json_from_string(response)
            
            if not validation_result:
                return {
                    "is_consistent": False,
                    "consistency_score": 0.0,
                    "conflicts": [],
                    "confirmations": [],
                    "overall_assessment": "验证失败"
                }
            
            return validation_result
            
        except Exception as e:
            logger.error(f"解析验证响应失败: {str(e)}")
            return {
                "is_consistent": False,
                "consistency_score": 0.0,
                "conflicts": [{"type": "system", "description": "系统错误", "severity": "high", "suggestion": "重新验证"}],
                "confirmations": [],
                "overall_assessment": "验证过程中发生错误"
            }


class CharacterAgent(BaseAgent):
    """角色管理代理"""
    
    def __init__(self, llm_service: LLMService):
        super().__init__(
            agent_type=AgentType.MEMORY,
            name="CharacterAgent"
        )
        self.llm_service = llm_service
    
    async def execute(self, context: AgentContext, **kwargs) -> AgentResult:
        """管理角色信息"""
        try:
            # 从上下文获取信息
            additional_context = context.additional_context or {}
            operation = additional_context.get('operation', 'update')  # update, query, analyze
            
            if operation == 'update':
                result = await self._update_character_info(additional_context)
            elif operation == 'query':
                result = await self._query_character_info(additional_context)
            elif operation == 'analyze':
                result = await self._analyze_character_development(additional_context)
            else:
                raise ValueError(f"不支持的操作类型: {operation}")
            
            return AgentResult(
                success=True,
                content=result,
                feedback=f"角色{operation}操作完成"
            )
            
        except Exception as e:
            logger.error(f"CharacterAgent执行失败: {str(e)}")
            return AgentResult(
                success=False,
                content=None,
                feedback=f"角色管理失败: {str(e)}"
            )
    
    async def _update_character_info(self, context: Dict) -> Dict[str, Any]:
        """更新角色信息"""
        new_content = context.get('new_content', '')
        current_characters = context.get('current_characters', {})
        
        prompt = f"""
作为角色管理专家，请分析以下新内容并更新角色信息。

当前角色信息：
{self._format_character_info(current_characters)}

新内容：
{new_content}

请识别并更新以下角色信息：
1. 新角色介绍
2. 现有角色的状态变化
3. 角色关系变化
4. 角色能力/技能变化
5. 角色心理状态变化
6. 角色目标/动机变化

请以JSON格式返回更新后的角色信息：
{{
    "characters": {{
        "角色名": {{
            "basic_info": {{
                "name": "姓名",
                "age": "年龄",
                "gender": "性别",
                "occupation": "职业"
            }},
            "personality": {{
                "traits": ["性格特征"],
                "values": ["价值观"],
                "fears": ["恐惧"],
                "desires": ["欲望"]
            }},
            "abilities": {{
                "skills": ["技能"],
                "powers": ["能力"],
                "limitations": ["限制"]
            }},
            "relationships": {{
                "关系对象": "关系描述"
            }},
            "current_state": {{
                "location": "当前位置",
                "status": "当前状态",
                "mood": "当前心情",
                "goals": ["当前目标"]
            }},
            "development": {{
                "arc": "角色弧光",
                "growth": ["成长记录"],
                "challenges": ["面临的挑战"]
            }}
        }}
    }},
    "relationship_changes": ["关系变化记录"],
    "updates_summary": ["本次更新的主要变化"]
}}
"""
        
        response = self.llm_service.generate_text(prompt)
        return self._parse_character_response(response, current_characters)
    
    async def _query_character_info(self, context: Dict) -> Dict[str, Any]:
        """查询角色信息"""
        query = context.get('query', '')
        current_characters = context.get('current_characters', {})
        
        prompt = f"""
作为角色信息查询专家，请根据查询请求从角色信息中提取相关信息。

查询请求：{query}

当前角色信息：
{self._format_character_info(current_characters)}

请提供准确的查询结果，包括：
1. 直接相关的角色信息
2. 相关的角色关系
3. 角色发展轨迹
4. 相关的背景信息

请以JSON格式返回查询结果：
{{
    "query": "查询内容",
    "relevant_characters": ["相关角色"],
    "character_details": {{
        "角色名": "详细信息"
    }},
    "relationships": ["相关关系"],
    "development_info": ["发展信息"],
    "confidence": 0.0-1.0
}}
"""
        
        response = self.llm_service.generate_text(prompt)
        return self._parse_query_response(response)
    
    async def _analyze_character_development(self, context: Dict) -> Dict[str, Any]:
        """分析角色发展"""
        character_name = context.get('character_name', '')
        current_characters = context.get('current_characters', {})
        story_progress = context.get('story_progress', '')
        
        prompt = f"""
作为角色发展分析专家，请分析指定角色的发展轨迹。

目标角色：{character_name}

当前角色信息：
{self._format_character_info(current_characters)}

故事进展：{story_progress}

请分析以下方面：
1. 角色成长轨迹
2. 性格变化
3. 能力发展
4. 关系演变
5. 目标变化
6. 未来发展预测

请以JSON格式返回分析结果：
{{
    "character_name": "角色名",
    "development_analysis": {{
        "growth_trajectory": "成长轨迹分析",
        "personality_changes": ["性格变化"],
        "ability_development": ["能力发展"],
        "relationship_evolution": ["关系演变"],
        "goal_changes": ["目标变化"]
    }},
    "current_status": {{
        "development_stage": "当前发展阶段",
        "key_challenges": ["关键挑战"],
        "growth_potential": ["成长潜力"]
    }},
    "future_predictions": {{
        "likely_developments": ["可能的发展"],
        "potential_conflicts": ["潜在冲突"],
        "growth_opportunities": ["成长机会"]
    }},
    "recommendations": ["发展建议"]
}}
"""
        
        response = self.llm_service.generate_text(prompt)
        return self._parse_analysis_response(response)
    
    def _format_character_info(self, characters: Dict) -> str:
        """格式化角色信息"""
        if not characters:
            return "暂无角色信息"
        
        formatted = []
        for char_name, char_info in characters.items():
            formatted.append(f"【{char_name}】")
            if isinstance(char_info, dict):
                for category, details in char_info.items():
                    formatted.append(f"  {category}: {details}")
            else:
                formatted.append(f"  {char_info}")
        
        return "\n".join(formatted)
    
    def _parse_character_response(self, response: str, current_characters: Dict) -> Dict[str, Any]:
        """解析角色更新响应"""
        try:
            from ..utils.json_utils import extract_json_from_string
            updated_characters = extract_json_from_string(response)
            
            if not updated_characters:
                return current_characters
            
            # 合并当前角色信息和更新
            merged_characters = current_characters.copy()
            if 'characters' in updated_characters:
                merged_characters.update(updated_characters['characters'])
            
            return {
                'characters': merged_characters,
                'relationship_changes': updated_characters.get('relationship_changes', []),
                'updates_summary': updated_characters.get('updates_summary', [])
            }
            
        except Exception as e:
            logger.error(f"解析角色响应失败: {str(e)}")
            return current_characters
    
    def _parse_query_response(self, response: str) -> Dict[str, Any]:
        """解析查询响应"""
        try:
            from ..utils.json_utils import extract_json_from_string
            query_result = extract_json_from_string(response)
            
            if not query_result:
                return {
                    "query": "查询失败",
                    "relevant_characters": [],
                    "character_details": {},
                    "relationships": [],
                    "development_info": [],
                    "confidence": 0.0
                }
            
            return query_result
            
        except Exception as e:
            logger.error(f"解析查询响应失败: {str(e)}")
            return {
                "query": "查询解析失败",
                "relevant_characters": [],
                "character_details": {},
                "relationships": [],
                "development_info": [],
                "confidence": 0.0
            }
    
    def _parse_analysis_response(self, response: str) -> Dict[str, Any]:
        """解析分析响应"""
        try:
            from ..utils.json_utils import extract_json_from_string
            analysis_result = extract_json_from_string(response)
            
            if not analysis_result:
                return {
                    "character_name": "未知",
                    "development_analysis": {},
                    "current_status": {},
                    "future_predictions": {},
                    "recommendations": []
                }
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"解析分析响应失败: {str(e)}")
            return {
                "character_name": "分析失败",
                "development_analysis": {},
                "current_status": {},
                "future_predictions": {},
                "recommendations": ["分析过程中发生错误"]
            }


class ForeshadowTrackerAgent(BaseAgent):
    """伏笔追踪代理"""
    
    def __init__(self, llm_service: LLMService):
        super().__init__(
            agent_type=AgentType.MEMORY,
            name="ForeshadowTrackerAgent"
        )
        self.llm_service = llm_service
    
    async def execute(self, context: AgentContext, **kwargs) -> AgentResult:
        """管理伏笔信息"""
        try:
            # 从上下文获取信息
            additional_context = context.additional_context or {}
            operation = additional_context.get('operation', 'track')  # track, resolve, analyze
            
            if operation == 'track':
                result = await self._track_foreshadows(additional_context)
            elif operation == 'resolve':
                result = await self._resolve_foreshadows(additional_context)
            elif operation == 'analyze':
                result = await self._analyze_foreshadows(additional_context)
            else:
                raise ValueError(f"不支持的操作类型: {operation}")
            
            return AgentResult(
                success=True,
                content=result,
                feedback=f"伏笔{operation}操作完成"
            )
            
        except Exception as e:
            logger.error(f"ForeshadowTrackerAgent执行失败: {str(e)}")
            return AgentResult(
                success=False,
                content=None,
                feedback=f"伏笔管理失败: {str(e)}"
            )
    
    async def _track_foreshadows(self, context: Dict) -> Dict[str, Any]:
        """追踪新伏笔"""
        new_content = context.get('new_content', '')
        current_foreshadows = context.get('current_foreshadows', {})
        
        prompt = f"""
作为伏笔追踪专家，请分析以下新内容并识别其中的伏笔。

当前伏笔记录：
{self._format_foreshadows(current_foreshadows)}

新内容：
{new_content}

请识别以下类型的伏笔：
1. 情节伏笔（未来事件的暗示）
2. 角色伏笔（角色身份、能力的暗示）
3. 世界观伏笔（世界规则、历史的暗示）
4. 冲突伏笔（未来冲突的暗示）
5. 主题伏笔（主题思想的暗示）

请以JSON格式返回识别结果：
{{
    "new_foreshadows": {{
        "伏笔ID": {{
            "type": "情节/角色/世界观/冲突/主题",
            "content": "伏笔内容",
            "location": "出现位置",
            "subtlety": "high/medium/low",
            "predicted_resolution": "预期解决方式",
            "importance": "high/medium/low",
            "related_elements": ["相关元素"]
        }}
    }},
    "updated_foreshadows": {{
        "现有伏笔ID": {{
            "status": "active/developing/resolved",
            "new_clues": ["新线索"],
            "development": "发展情况"
        }}
    }},
    "tracking_summary": ["追踪总结"]
}}
"""
        
        response = self.llm_service.generate_text(prompt)
        return self._parse_tracking_response(response, current_foreshadows)
    
    async def _resolve_foreshadows(self, context: Dict) -> Dict[str, Any]:
        """解决伏笔"""
        content = context.get('content', '')
        current_foreshadows = context.get('current_foreshadows', {})
        
        prompt = f"""
作为伏笔解决专家，请分析以下内容中哪些伏笔得到了解决。

当前伏笔记录：
{self._format_foreshadows(current_foreshadows)}

分析内容：
{content}

请识别：
1. 完全解决的伏笔
2. 部分解决的伏笔
3. 解决方式是否合理
4. 是否有新的伏笔产生

请以JSON格式返回解决结果：
{{
    "resolved_foreshadows": {{
        "伏笔ID": {{
            "resolution_type": "complete/partial",
            "resolution_content": "解决内容",
            "satisfaction_level": "high/medium/low",
            "resolution_method": "解决方式",
            "impact": "解决影响"
        }}
    }},
    "partially_resolved": {{
        "伏笔ID": {{
            "progress": "进展情况",
            "remaining_aspects": ["未解决方面"],
            "next_steps": ["下一步预期"]
        }}
    }},
    "resolution_quality": {{
        "overall_satisfaction": 0.0-1.0,
        "logical_consistency": 0.0-1.0,
        "emotional_impact": 0.0-1.0,
        "surprise_factor": 0.0-1.0
    }},
    "resolution_summary": ["解决总结"]
}}
"""
        
        response = self.llm_service.generate_text(prompt)
        return self._parse_resolution_response(response)
    
    async def _analyze_foreshadows(self, context: Dict) -> Dict[str, Any]:
        """分析伏笔状态"""
        current_foreshadows = context.get('current_foreshadows', {})
        story_progress = context.get('story_progress', '')
        
        prompt = f"""
作为伏笔分析专家，请分析当前伏笔的整体状态。

当前伏笔记录：
{self._format_foreshadows(current_foreshadows)}

故事进展：{story_progress}

请分析：
1. 伏笔的分布和密度
2. 伏笔的解决进度
3. 伏笔的质量评估
4. 潜在的伏笔问题
5. 改进建议

请以JSON格式返回分析结果：
{{
    "foreshadow_statistics": {{
        "total_count": 0,
        "active_count": 0,
        "resolved_count": 0,
        "by_type": {{"类型": "数量"}},
        "by_importance": {{"重要性": "数量"}}
    }},
    "quality_assessment": {{
        "overall_quality": 0.0-1.0,
        "distribution_balance": 0.0-1.0,
        "resolution_pace": 0.0-1.0,
        "subtlety_level": 0.0-1.0
    }},
    "potential_issues": [
        {{
            "issue": "问题描述",
            "severity": "high/medium/low",
            "recommendation": "改进建议"
        }}
    ],
    "upcoming_resolutions": ["即将解决的伏笔"],
    "recommendations": ["整体建议"]
}}
"""
        
        response = self.llm_service.generate_text(prompt)
        return self._parse_analysis_response(response)
    
    def _format_foreshadows(self, foreshadows: Dict) -> str:
        """格式化伏笔信息"""
        if not foreshadows:
            return "暂无伏笔记录"
        
        formatted = []
        for foreshadow_id, foreshadow_info in foreshadows.items():
            formatted.append(f"【{foreshadow_id}】")
            if isinstance(foreshadow_info, dict):
                for key, value in foreshadow_info.items():
                    formatted.append(f"  {key}: {value}")
            else:
                formatted.append(f"  {foreshadow_info}")
        
        return "\n".join(formatted)
    
    def _parse_tracking_response(self, response: str, current_foreshadows: Dict) -> Dict[str, Any]:
        """解析追踪响应"""
        try:
            from ..utils.json_utils import extract_json_from_string
            tracking_result = extract_json_from_string(response)
            
            if not tracking_result:
                return current_foreshadows
            
            # 合并当前伏笔和新伏笔
            merged_foreshadows = current_foreshadows.copy()
            
            # 添加新伏笔
            new_foreshadows = tracking_result.get('new_foreshadows', {})
            merged_foreshadows.update(new_foreshadows)
            
            # 更新现有伏笔
            updated_foreshadows = tracking_result.get('updated_foreshadows', {})
            for foreshadow_id, updates in updated_foreshadows.items():
                if foreshadow_id in merged_foreshadows:
                    merged_foreshadows[foreshadow_id].update(updates)
            
            return {
                'foreshadows': merged_foreshadows,
                'tracking_summary': tracking_result.get('tracking_summary', [])
            }
            
        except Exception as e:
            logger.error(f"解析追踪响应失败: {str(e)}")
            return current_foreshadows
    
    def _parse_resolution_response(self, response: str) -> Dict[str, Any]:
        """解析解决响应"""
        try:
            from ..utils.json_utils import extract_json_from_string
            resolution_result = extract_json_from_string(response)
            
            if not resolution_result:
                return {
                    "resolved_foreshadows": {},
                    "partially_resolved": {},
                    "resolution_quality": {},
                    "resolution_summary": []
                }
            
            return resolution_result
            
        except Exception as e:
            logger.error(f"解析解决响应失败: {str(e)}")
            return {
                "resolved_foreshadows": {},
                "partially_resolved": {},
                "resolution_quality": {},
                "resolution_summary": ["解析过程中发生错误"]
            }
    
    def _parse_analysis_response(self, response: str) -> Dict[str, Any]:
        """解析分析响应"""
        try:
            from ..utils.json_utils import extract_json_from_string
            analysis_result = extract_json_from_string(response)
            
            if not analysis_result:
                return {
                    "foreshadow_statistics": {},
                    "quality_assessment": {},
                    "potential_issues": [],
                    "upcoming_resolutions": [],
                    "recommendations": []
                }
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"解析分析响应失败: {str(e)}")
            return {
                "foreshadow_statistics": {},
                "quality_assessment": {},
                "potential_issues": [{"issue": "分析过程中发生错误", "severity": "high", "recommendation": "重新分析"}],
                "upcoming_resolutions": [],
                "recommendations": ["分析过程中发生错误"]
            }


class TimelineAgent(BaseAgent):
    """时间线管理代理"""
    
    def __init__(self, llm_service: LLMService):
        super().__init__(
            agent_type=AgentType.MEMORY,
            name="TimelineAgent"
        )
        self.llm_service = llm_service
    
    async def execute(self, context: AgentContext, **kwargs) -> AgentResult:
        """管理时间线"""
        try:
            # 从上下文获取信息
            additional_context = context.additional_context or {}
            operation = additional_context.get('operation', 'update')  # update, query, validate
            
            if operation == 'update':
                result = await self._update_timeline(additional_context)
            elif operation == 'query':
                result = await self._query_timeline(additional_context)
            elif operation == 'validate':
                result = await self._validate_timeline(additional_context)
            else:
                raise ValueError(f"不支持的操作类型: {operation}")
            
            return AgentResult(
                success=True,
                content=result,
                feedback=f"时间线{operation}操作完成"
            )
            
        except Exception as e:
            logger.error(f"TimelineAgent执行失败: {str(e)}")
            return AgentResult(
                success=False,
                content=None,
                feedback=f"时间线管理失败: {str(e)}"
            )
    
    async def _update_timeline(self, context: Dict) -> Dict[str, Any]:
        """更新时间线"""
        new_content = context.get('new_content', '')
        current_timeline = context.get('current_timeline', [])
        
        prompt = f"""
作为时间线管理专家，请分析以下新内容并更新时间线。

当前时间线：
{self._format_timeline(current_timeline)}

新内容：
{new_content}

请识别并记录：
1. 新的时间事件
2. 时间顺序关系
3. 持续时间信息
4. 时间跨度变化
5. 重要时间节点

请以JSON格式返回更新后的时间线：
{{
    "timeline_events": [
        {{
            "event_id": "事件ID",
            "timestamp": "时间戳",
            "event_type": "开始/结束/瞬间/持续",
            "description": "事件描述",
            "duration": "持续时间",
            "participants": ["参与者"],
            "location": "地点",
            "importance": "high/medium/low",
            "related_events": ["相关事件ID"]
        }}
    ],
    "time_relationships": [
        {{
            "event1": "事件1ID",
            "event2": "事件2ID",
            "relationship": "before/after/during/overlaps",
            "time_gap": "时间间隔"
        }}
    ],
    "timeline_summary": ["时间线更新总结"]
}}
"""
        
        response = self.llm_service.generate_text(prompt)
        return self._parse_timeline_response(response, current_timeline)
    
    async def _query_timeline(self, context: Dict) -> Dict[str, Any]:
        """查询时间线"""
        query = context.get('query', '')
        current_timeline = context.get('current_timeline', [])
        
        prompt = f"""
作为时间线查询专家，请根据查询请求从时间线中提取相关信息。

查询请求：{query}

当前时间线：
{self._format_timeline(current_timeline)}

请提供：
1. 相关的时间事件
2. 时间顺序关系
3. 时间间隔信息
4. 相关背景

请以JSON格式返回查询结果：
{{
    "query": "查询内容",
    "relevant_events": [
        {{
            "event_id": "事件ID",
            "timestamp": "时间戳",
            "description": "事件描述",
            "relevance": "相关性说明"
        }}
    ],
    "time_relationships": ["时间关系"],
    "timeline_context": "时间线背景",
    "confidence": 0.0-1.0
}}
"""
        
        response = self.llm_service.generate_text(prompt)
        return self._parse_query_response(response)
    
    async def _validate_timeline(self, context: Dict) -> Dict[str, Any]:
        """验证时间线一致性"""
        content = context.get('content', '')
        current_timeline = context.get('current_timeline', [])
        
        prompt = f"""
作为时间线验证专家，请检查以下内容的时间逻辑是否与时间线一致。

待验证内容：
{content}

当前时间线：
{self._format_timeline(current_timeline)}

请检查：
1. 时间顺序是否正确
2. 时间间隔是否合理
3. 事件持续时间是否一致
4. 是否存在时间矛盾

请以JSON格式返回验证结果：
{{
    "is_consistent": true/false,
    "consistency_score": 0.0-1.0,
    "time_conflicts": [
        {{
            "type": "顺序/间隔/持续时间/逻辑",
            "description": "冲突描述",
            "severity": "high/medium/low",
            "suggestion": "修正建议"
        }}
    ],
    "confirmed_aspects": ["确认正确的方面"],
    "overall_assessment": "整体评估"
}}
"""
        
        response = self.llm_service.generate_text(prompt)
        return self._parse_validation_response(response)
    
    def _format_timeline(self, timeline: List) -> str:
        """格式化时间线"""
        if not timeline:
            return "暂无时间线记录"
        
        formatted = []
        for i, event in enumerate(timeline, 1):
            if isinstance(event, dict):
                formatted.append(f"{i}. {event.get('timestamp', '未知时间')}: {event.get('description', '未知事件')}")
            else:
                formatted.append(f"{i}. {event}")
        
        return "\n".join(formatted)
    
    def _parse_timeline_response(self, response: str, current_timeline: List) -> Dict[str, Any]:
        """解析时间线更新响应"""
        try:
            from ..utils.json_utils import extract_json_from_string
            timeline_result = extract_json_from_string(response)
            
            if not timeline_result:
                return {'timeline': current_timeline}
            
            # 合并当前时间线和新事件
            merged_timeline = current_timeline.copy()
            new_events = timeline_result.get('timeline_events', [])
            merged_timeline.extend(new_events)
            
            # 按时间戳排序
            merged_timeline.sort(key=lambda x: x.get('timestamp', '') if isinstance(x, dict) else '')
            
            return {
                'timeline': merged_timeline,
                'time_relationships': timeline_result.get('time_relationships', []),
                'timeline_summary': timeline_result.get('timeline_summary', [])
            }
            
        except Exception as e:
            logger.error(f"解析时间线响应失败: {str(e)}")
            return {'timeline': current_timeline}
    
    def _parse_query_response(self, response: str) -> Dict[str, Any]:
        """解析查询响应"""
        try:
            from ..utils.json_utils import extract_json_from_string
            query_result = extract_json_from_string(response)
            
            if not query_result:
                return {
                    "query": "查询失败",
                    "relevant_events": [],
                    "time_relationships": [],
                    "timeline_context": "",
                    "confidence": 0.0
                }
            
            return query_result
            
        except Exception as e:
            logger.error(f"解析查询响应失败: {str(e)}")
            return {
                "query": "查询解析失败",
                "relevant_events": [],
                "time_relationships": [],
                "timeline_context": "",
                "confidence": 0.0
            }
    
    def _parse_validation_response(self, response: str) -> Dict[str, Any]:
        """解析验证响应"""
        try:
            from ..utils.json_utils import extract_json_from_string
            validation_result = extract_json_from_string(response)
            
            if not validation_result:
                return {
                    "is_consistent": False,
                    "consistency_score": 0.0,
                    "time_conflicts": [],
                    "confirmed_aspects": [],
                    "overall_assessment": "验证失败"
                }
            
            return validation_result
            
        except Exception as e:
            logger.error(f"解析验证响应失败: {str(e)}")
            return {
                "is_consistent": False,
                "consistency_score": 0.0,
                "time_conflicts": [{"type": "system", "description": "系统错误", "severity": "high", "suggestion": "重新验证"}],
                "confirmed_aspects": [],
                "overall_assessment": "验证过程中发生错误"
            }


class VoiceAgent(BaseAgent):
    """角色声音管理代理"""
    
    def __init__(self, llm_service: LLMService):
        super().__init__(
            agent_type=AgentType.MEMORY,
            name="VoiceAgent"
        )
        self.llm_service = llm_service
    
    async def execute(self, context: AgentContext, **kwargs) -> AgentResult:
        """管理角色声音"""
        try:
            # 从上下文获取信息
            additional_context = context.additional_context or {}
            operation = additional_context.get('operation', 'update')  # update, analyze, generate
            
            if operation == 'update':
                result = await self._update_voice_profiles(additional_context)
            elif operation == 'analyze':
                result = await self._analyze_voice_consistency(additional_context)
            elif operation == 'generate':
                result = await self._generate_voice_sample(additional_context)
            else:
                raise ValueError(f"不支持的操作类型: {operation}")
            
            return AgentResult(
                success=True,
                content=result,
                feedback=f"角色声音{operation}操作完成"
            )
            
        except Exception as e:
            logger.error(f"VoiceAgent执行失败: {str(e)}")
            return AgentResult(
                success=False,
                content=None,
                feedback=f"角色声音管理失败: {str(e)}"
            )
    
    async def _update_voice_profiles(self, context: Dict) -> Dict[str, Any]:
        """更新角色声音档案"""
        new_content = context.get('new_content', '')
        current_voices = context.get('current_voices', {})
        
        prompt = f"""
作为角色声音分析专家，请分析以下新内容并更新角色声音档案。

当前声音档案：
{self._format_voice_profiles(current_voices)}

新内容：
{new_content}

请分析并更新：
1. 语言风格特征
2. 词汇使用偏好
3. 句式结构特点
4. 情感表达方式
5. 说话习惯

请以JSON格式返回更新后的声音档案：
{{
    "voice_profiles": {{
        "角色名": {{
            "language_style": {{
                "formality": "formal/informal/mixed",
                "tone": "friendly/serious/humorous/etc",
                "pace": "fast/slow/moderate",
                "complexity": "simple/complex/varied"
            }},
            "vocabulary": {{
                "preferred_words": ["常用词汇"],
                "avoided_words": ["避免词汇"],
                "technical_terms": ["专业术语"],
                "catchphrases": ["口头禅"]
            }},
            "sentence_structure": {{
                "average_length": "short/medium/long",
                "complexity": "simple/complex/varied",
                "patterns": ["句式模式"]
            }},
            "emotional_expression": {{
                "directness": "direct/indirect/mixed",
                "intensity": "high/medium/low",
                "methods": ["表达方式"]
            }},
            "speech_habits": {{
                "interruptions": "frequent/rare/never",
                "hesitations": "common/occasional/rare",
                "emphasis": ["强调方式"]
            }},
            "dialogue_samples": ["对话样本"]
        }}
    }},
    "voice_changes": ["声音变化记录"],
    "updates_summary": ["更新总结"]
}}
"""
        
        response = self.llm_service.generate_text(prompt)
        return self._parse_voice_response(response, current_voices)
    
    async def _analyze_voice_consistency(self, context: Dict) -> Dict[str, Any]:
        """分析声音一致性"""
        content = context.get('content', '')
        current_voices = context.get('current_voices', {})
        
        prompt = f"""
作为声音一致性分析专家，请分析以下内容中角色声音的一致性。

待分析内容：
{content}

当前声音档案：
{self._format_voice_profiles(current_voices)}

请分析：
1. 各角色声音是否与档案一致
2. 声音区分度是否足够
3. 是否存在声音混淆
4. 声音发展是否合理

请以JSON格式返回分析结果：
{{
    "consistency_analysis": {{
        "角色名": {{
            "consistency_score": 0.0-1.0,
            "consistent_aspects": ["一致的方面"],
            "inconsistent_aspects": ["不一致的方面"],
            "development_notes": ["发展说明"]
        }}
    }},
    "voice_distinction": {{
        "overall_distinction": 0.0-1.0,
        "clear_distinctions": ["清晰区分的角色对"],
        "potential_confusion": ["可能混淆的角色对"]
    }},
    "recommendations": [
        {{
            "character": "角色名",
            "issue": "问题描述",
            "suggestion": "改进建议"
        }}
    ],
    "overall_assessment": "整体评估"
}}
"""
        
        response = self.llm_service.generate_text(prompt)
        return self._parse_analysis_response(response)
    
    async def _generate_voice_sample(self, context: Dict) -> Dict[str, Any]:
        """生成声音样本"""
        character_name = context.get('character_name', '')
        situation = context.get('situation', '')
        current_voices = context.get('current_voices', {})
        
        prompt = f"""
作为角色声音生成专家，请为指定角色生成符合其声音特征的对话样本。

目标角色：{character_name}

情境：{situation}

当前声音档案：
{self._format_voice_profiles(current_voices)}

请生成：
1. 符合角色声音特征的对话
2. 不同情绪状态下的表达
3. 与其他角色的对话差异

请以JSON格式返回生成结果：
{{
    "character_name": "角色名",
    "situation": "情境描述",
    "dialogue_samples": {{
        "normal": "正常状态对话",
        "excited": "兴奋状态对话",
        "angry": "愤怒状态对话",
        "sad": "悲伤状态对话",
        "surprised": "惊讶状态对话"
    }},
    "voice_features": {{
        "key_characteristics": ["关键特征"],
        "distinguishing_elements": ["区分要素"],
        "consistency_notes": ["一致性说明"]
    }},
    "usage_guidelines": ["使用指南"]
}}
"""
        
        response = self.llm_service.generate_text(prompt)
        return self._parse_generation_response(response)
    
    def _format_voice_profiles(self, voices: Dict) -> str:
        """格式化声音档案"""
        if not voices:
            return "暂无声音档案"
        
        formatted = []
        for char_name, voice_info in voices.items():
            formatted.append(f"【{char_name}】")
            if isinstance(voice_info, dict):
                for category, details in voice_info.items():
                    formatted.append(f"  {category}: {details}")
            else:
                formatted.append(f"  {voice_info}")
        
        return "\n".join(formatted)
    
    def _parse_voice_response(self, response: str, current_voices: Dict) -> Dict[str, Any]:
        """解析声音更新响应"""
        try:
            from ..utils.json_utils import extract_json_from_string
            voice_result = extract_json_from_string(response)
            
            if not voice_result:
                return current_voices
            
            # 合并当前声音档案和更新
            merged_voices = current_voices.copy()
            if 'voice_profiles' in voice_result:
                merged_voices.update(voice_result['voice_profiles'])
            
            return {
                'voice_profiles': merged_voices,
                'voice_changes': voice_result.get('voice_changes', []),
                'updates_summary': voice_result.get('updates_summary', [])
            }
            
        except Exception as e:
            logger.error(f"解析声音响应失败: {str(e)}")
            return current_voices
    
    def _parse_analysis_response(self, response: str) -> Dict[str, Any]:
        """解析分析响应"""
        try:
            from ..utils.json_utils import extract_json_from_string
            analysis_result = extract_json_from_string(response)
            
            if not analysis_result:
                return {
                    "consistency_analysis": {},
                    "voice_distinction": {},
                    "recommendations": [],
                    "overall_assessment": "分析失败"
                }
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"解析分析响应失败: {str(e)}")
            return {
                "consistency_analysis": {},
                "voice_distinction": {},
                "recommendations": [{"character": "未知", "issue": "分析过程中发生错误", "suggestion": "重新分析"}],
                "overall_assessment": "分析过程中发生错误"
            }
    
    def _parse_generation_response(self, response: str) -> Dict[str, Any]:
        """解析生成响应"""
        try:
            from ..utils.json_utils import extract_json_from_string
            generation_result = extract_json_from_string(response)
            
            if not generation_result:
                return {
                    "character_name": "未知",
                    "situation": "未知",
                    "dialogue_samples": {},
                    "voice_features": {},
                    "usage_guidelines": []
                }
            
            return generation_result
            
        except Exception as e:
            logger.error(f"解析生成响应失败: {str(e)}")
            return {
                "character_name": "生成失败",
                "situation": "未知",
                "dialogue_samples": {},
                "voice_features": {},
                "usage_guidelines": ["生成过程中发生错误"]
            } 