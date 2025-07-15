from typing import Dict, Any, List, Optional
import json
import logging
from datetime import datetime

from .base import PlanningAgent, AgentResult, AgentContext, ValidationResult
from .memory import MemoryFabric, MemoryLayerType
from ..services.llm_service import LLMService

logger = logging.getLogger(__name__)

class StoryBlueprintAgent(PlanningAgent):
    """故事蓝图Agent - 生成卷级蓝图"""
    
    def __init__(self, llm_service: LLMService):
        super().__init__("story_blueprint")
        self.llm_service = llm_service
    
    def plan(self, context: AgentContext, **kwargs) -> AgentResult:
        """生成卷级蓝图"""
        try:
            # 获取小说基本信息和当前进度
            novel_config = kwargs.get("novel_config", {})
            current_word_count = context.current_word_count or 0
            target_word_count = context.target_word_count or 1000000  # 默认100万字
            
            # 计算小说进度
            progress_ratio = current_word_count / target_word_count
            
            # 从记忆网络获取上下文
            memory_context = {}
            if context.memory_fabric:
                memory_context = context.memory_fabric.get_memory_summary()
            
            # 构建蓝图生成提示
            blueprint_prompt = self._build_blueprint_prompt(
                novel_config,
                progress_ratio,
                memory_context,
                context.current_volume or 1
            )
            
            # 调用LLM生成蓝图
            llm_response = self.llm_service.generate_text(
                blueprint_prompt,
                model="openai/gpt-4o",
                max_tokens=1500
            )
            
            # 解析蓝图
            blueprint = self._parse_blueprint(llm_response)
            
            if not blueprint:
                return AgentResult(
                    success=False,
                    content=None,
                    feedback="蓝图解析失败"
                )
            
            # 评估蓝图质量
            quality_score = self._evaluate_blueprint_quality(blueprint)
            
            return AgentResult(
                success=True,
                content=blueprint,
                score=quality_score,
                metadata={
                    "volume": context.current_volume,
                    "progress_ratio": progress_ratio,
                    "generated_at": datetime.now().isoformat()
                }
            )
            
        except Exception as e:
            self.logger.error(f"蓝图生成失败: {e}")
            return AgentResult(
                success=False,
                content=None,
                feedback=f"蓝图生成异常: {str(e)}"
            )
    
    def _build_blueprint_prompt(self, novel_config: Dict[str, Any], progress_ratio: float, 
                               memory_context: Dict[str, Any], volume_number: int) -> str:
        """构建蓝图生成提示"""
        
        # 根据进度确定故事阶段
        if progress_ratio < 0.2:
            story_phase = "开篇建立"
        elif progress_ratio < 0.5:
            story_phase = "冲突发展"
        elif progress_ratio < 0.8:
            story_phase = "高潮准备"
        else:
            story_phase = "结局收尾"
        
        prompt = f"""
你是一位资深的小说策划师，负责为长篇小说创建卷级蓝图。

**小说基本信息：**
- 标题：{novel_config.get('title', '未命名小说')}
- 核心概念：{novel_config.get('high_level_concept', '暂无')}
- 目标字数：{novel_config.get('target_word_count', 1000000)}字
- 当前进度：{progress_ratio:.1%}
- 故事阶段：{story_phase}

**当前卷信息：**
- 卷号：第{volume_number}卷
- 预期在整体故事中的作用：{story_phase}

**记忆上下文：**
{json.dumps(memory_context, ensure_ascii=False, indent=2)}

**任务要求：**
请为第{volume_number}卷创建详细的故事蓝图，包含以下要素：

1. **核心冲突**：本卷的主要矛盾和冲突点
2. **关键角色**：本卷中重要的角色及其作用
3. **情感主线**：本卷要传达的核心情感和主题
4. **高潮事件**：本卷的关键转折点和高潮
5. **节奏控制**：本卷的故事节奏安排
6. **与整体的联系**：本卷如何推进整体故事

**输出格式（JSON）：**
```json
{{
    "volume_number": {volume_number},
    "title": "卷标题",
    "core_conflict": "核心冲突描述",
    "key_characters": [
        {{
            "name": "角色名",
            "role": "在本卷中的作用",
            "development": "角色发展轨迹"
        }}
    ],
    "emotional_arc": "情感主线描述",
    "climax_events": [
        {{
            "event": "事件描述",
            "chapter_range": "预计章节范围",
            "significance": "事件重要性"
        }}
    ],
    "pacing_strategy": "节奏控制策略",
    "story_connection": "与整体故事的联系",
    "estimated_chapters": "预计章节数",
    "themes": ["主题1", "主题2"]
}}
```

请确保蓝图符合当前故事进度，与已有内容保持一致，并推进整体故事发展。
"""
        return prompt
    
    def _parse_blueprint(self, llm_response: str) -> Optional[Dict[str, Any]]:
        """解析蓝图响应"""
        try:
            # 提取JSON部分
            json_start = llm_response.find('{')
            json_end = llm_response.rfind('}') + 1
            
            if json_start == -1 or json_end == 0:
                return None
            
            json_str = llm_response[json_start:json_end]
            blueprint = json.loads(json_str)
            
            # 验证必需字段
            required_fields = ['volume_number', 'title', 'core_conflict', 'key_characters']
            if not all(field in blueprint for field in required_fields):
                return None
            
            return blueprint
            
        except json.JSONDecodeError:
            return None
    
    def _evaluate_blueprint_quality(self, blueprint: Dict[str, Any]) -> float:
        """评估蓝图质量"""
        score = 0.0
        
        # 检查完整性
        if blueprint.get('core_conflict'):
            score += 0.2
        if blueprint.get('key_characters'):
            score += 0.2
        if blueprint.get('emotional_arc'):
            score += 0.2
        if blueprint.get('climax_events'):
            score += 0.2
        if blueprint.get('story_connection'):
            score += 0.2
        
        return score

class ArcOutlineAgent(PlanningAgent):
    """情节段Agent - 将蓝图细化为情节段"""
    
    def __init__(self, llm_service: LLMService):
        super().__init__("arc_outline")
        self.llm_service = llm_service
    
    def plan(self, context: AgentContext, **kwargs) -> AgentResult:
        """生成情节段大纲"""
        try:
            volume_blueprint = kwargs.get("volume_blueprint")
            if not volume_blueprint:
                return AgentResult(
                    success=False,
                    content=None,
                    feedback="缺少卷级蓝图"
                )
            
            # 获取记忆上下文
            memory_context = {}
            if context.memory_fabric:
                memory_context = context.memory_fabric.get_context_for_chapter(
                    context.current_chapter or 0,
                    context_window=10
                )
            
            # 构建情节段生成提示
            outline_prompt = self._build_outline_prompt(
                volume_blueprint,
                memory_context,
                context.current_arc or 1
            )
            
            # 调用LLM生成情节段
            llm_response = self.llm_service.generate_text(
                outline_prompt,
                model="openai/gpt-4o",
                max_tokens=1500
            )
            
            # 解析情节段
            arc_outline = self._parse_outline(llm_response)
            
            if not arc_outline:
                return AgentResult(
                    success=False,
                    content=None,
                    feedback="情节段解析失败"
                )
            
            # 评估情节段质量
            quality_score = self._evaluate_outline_quality(arc_outline)
            
            return AgentResult(
                success=True,
                content=arc_outline,
                score=quality_score,
                metadata={
                    "arc_number": context.current_arc,
                    "volume_number": context.current_volume,
                    "generated_at": datetime.now().isoformat()
                }
            )
            
        except Exception as e:
            self.logger.error(f"情节段生成失败: {e}")
            return AgentResult(
                success=False,
                content=None,
                feedback=f"情节段生成异常: {str(e)}"
            )
    
    def _build_outline_prompt(self, volume_blueprint: Dict[str, Any], 
                             memory_context: Dict[str, Any], arc_number: int) -> str:
        """构建情节段生成提示"""
        
        prompt = f"""
你是一位专业的小说结构师，负责将卷级蓝图细化为具体的情节段。

**卷级蓝图：**
{json.dumps(volume_blueprint, ensure_ascii=False, indent=2)}

**记忆上下文：**
{json.dumps(memory_context, ensure_ascii=False, indent=2)}

**当前情节段：**
- 情节段号：第{arc_number}段
- 预计涵盖：5-10章

**任务要求：**
请根据卷级蓝图，为第{arc_number}情节段创建详细大纲，包含：

1. **情节段主题**：本段的核心主题
2. **起始状态**：本段开始时的情况
3. **结束状态**：本段结束时的情况
4. **章节规划**：每章的核心事件和目标
5. **冲突升级**：冲突如何在本段中发展
6. **角色发展**：主要角色在本段中的变化
7. **情感节点**：关键的情感转折点

**输出格式（JSON）：**
```json
{{
    "arc_number": {arc_number},
    "title": "情节段标题",
    "theme": "核心主题",
    "starting_state": "起始状态描述",
    "ending_state": "结束状态描述",
    "chapters": [
        {{
            "chapter_number": 1,
            "title": "章节标题",
            "core_event": "核心事件",
            "character_focus": "重点角色",
            "conflict_development": "冲突发展",
            "emotional_beat": "情感节点",
            "plot_advancement": "情节推进"
        }}
    ],
    "conflict_escalation": "冲突升级策略",
    "character_arcs": [
        {{
            "character": "角色名",
            "development": "发展轨迹"
        }}
    ],
    "emotional_nodes": [
        {{
            "chapter": "章节",
            "emotion": "情感类型",
            "trigger": "触发事件"
        }}
    ]
}}
```

请确保情节段与卷级蓝图一致，章节安排合理，节奏控制得当。
"""
        return prompt
    
    def _parse_outline(self, llm_response: str) -> Optional[Dict[str, Any]]:
        """解析情节段响应"""
        try:
            # 提取JSON部分
            json_start = llm_response.find('{')
            json_end = llm_response.rfind('}') + 1
            
            if json_start == -1 or json_end == 0:
                return None
            
            json_str = llm_response[json_start:json_end]
            outline = json.loads(json_str)
            
            # 验证必需字段
            required_fields = ['arc_number', 'title', 'chapters']
            if not all(field in outline for field in required_fields):
                return None
            
            return outline
            
        except json.JSONDecodeError:
            return None
    
    def _evaluate_outline_quality(self, outline: Dict[str, Any]) -> float:
        """评估情节段质量"""
        score = 0.0
        
        # 检查完整性
        if outline.get('theme'):
            score += 0.15
        if outline.get('chapters') and len(outline['chapters']) >= 5:
            score += 0.3
        if outline.get('conflict_escalation'):
            score += 0.2
        if outline.get('character_arcs'):
            score += 0.2
        if outline.get('emotional_nodes'):
            score += 0.15
        
        return score

class PlanningEvaluationAgent(PlanningAgent):
    """规划评估Agent - 评估规划完成度"""
    
    def __init__(self, llm_service: LLMService):
        super().__init__("planning_evaluation")
        self.llm_service = llm_service
    
    def plan(self, context: AgentContext, **kwargs) -> AgentResult:
        """评估当前规划的完成度"""
        try:
            evaluation_type = kwargs.get("evaluation_type", "arc")  # "arc" or "volume"
            
            # 获取记忆上下文
            memory_context = {}
            if context.memory_fabric:
                memory_context = context.memory_fabric.get_memory_summary()
            
            if evaluation_type == "arc":
                result = self._evaluate_arc_completion(context, memory_context)
            else:
                result = self._evaluate_volume_completion(context, memory_context)
            
            return result
            
        except Exception as e:
            self.logger.error(f"规划评估失败: {e}")
            return AgentResult(
                success=False,
                content=None,
                feedback=f"规划评估异常: {str(e)}"
            )
    
    def _evaluate_arc_completion(self, context: AgentContext, 
                                     memory_context: Dict[str, Any]) -> AgentResult:
        """评估情节段完成度"""
        
        # 构建评估提示
        prompt = f"""
你是一位专业的故事分析师，负责评估当前情节段的完成度。

**当前上下文：**
- 小说ID：{context.novel_id}
- 当前卷：{context.current_volume}
- 当前情节段：{context.current_arc}
- 当前章节：{context.current_chapter}

**记忆上下文：**
{json.dumps(memory_context, ensure_ascii=False, indent=2)}

**评估任务：**
请分析当前情节段的完成情况，判断是否需要：
1. 继续当前情节段
2. 开始新的情节段
3. 进入新的卷

**输出格式（JSON）：**
```json
{{
    "completion_status": "continuing|arc_complete|volume_complete",
    "completion_percentage": 0.85,
    "analysis": "详细分析",
    "recommendations": [
        "建议1",
        "建议2"
    ],
    "next_action": "continue_arc|start_new_arc|start_new_volume",
    "reasons": [
        "原因1",
        "原因2"
    ]
}}
```

请基于故事发展和情节完整性进行评估。
"""
        
        # 调用LLM进行评估
        llm_response = self.llm_service.generate_text(
            prompt,
            model="openai/gpt-4o",
            max_tokens=1000
        )
        
        # 解析评估结果
        evaluation = self._parse_evaluation(llm_response)
        
        if not evaluation:
            return AgentResult(
                success=False,
                content=None,
                feedback="评估结果解析失败"
            )
        
        return AgentResult(
            success=True,
            content=evaluation,
            score=evaluation.get("completion_percentage", 0.0),
            metadata={
                "evaluation_type": "arc",
                "evaluated_at": datetime.now().isoformat()
            }
        )
    
    def _evaluate_volume_completion(self, context: AgentContext, 
                                        memory_context: Dict[str, Any]) -> AgentResult:
        """评估卷完成度"""
        
        # 构建评估提示
        prompt = f"""
你是一位专业的故事分析师，负责评估当前卷的完成度。

**当前上下文：**
- 小说ID：{context.novel_id}
- 当前卷：{context.current_volume}
- 当前章节：{context.current_chapter}
- 当前字数：{context.current_word_count}
- 目标字数：{context.target_word_count}

**记忆上下文：**
{json.dumps(memory_context, ensure_ascii=False, indent=2)}

**评估任务：**
请分析当前卷的完成情况，判断卷级蓝图的目标是否达成。

**输出格式（JSON）：**
```json
{{
    "completion_status": "continuing|volume_complete|story_complete",
    "completion_percentage": 0.75,
    "blueprint_goals_met": true,
    "analysis": "详细分析",
    "key_achievements": [
        "成就1",
        "成就2"
    ],
    "remaining_goals": [
        "剩余目标1",
        "剩余目标2"
    ],
    "next_action": "continue_volume|start_new_volume|complete_story"
}}
```

请基于卷级蓝图的目标进行评估。
"""
        
        # 调用LLM进行评估
        llm_response = self.llm_service.generate_text(
            prompt,
            model="openai/gpt-4o",
            max_tokens=1000
        )
        
        # 解析评估结果
        evaluation = self._parse_evaluation(llm_response)
        
        if not evaluation:
            return AgentResult(
                success=False,
                content=None,
                feedback="评估结果解析失败"
            )
        
        return AgentResult(
            success=True,
            content=evaluation,
            score=evaluation.get("completion_percentage", 0.0),
            metadata={
                "evaluation_type": "volume",
                "evaluated_at": datetime.now().isoformat()
            }
        )
    
    def _parse_evaluation(self, llm_response: str) -> Optional[Dict[str, Any]]:
        """解析评估响应"""
        try:
            # 提取JSON部分
            json_start = llm_response.find('{')
            json_end = llm_response.rfind('}') + 1
            
            if json_start == -1 or json_end == 0:
                return None
            
            json_str = llm_response[json_start:json_end]
            evaluation = json.loads(json_str)
            
            # 验证必需字段
            required_fields = ['completion_status', 'completion_percentage', 'analysis']
            if not all(field in evaluation for field in required_fields):
                return None
            
            return evaluation
            
        except json.JSONDecodeError:
            return None 