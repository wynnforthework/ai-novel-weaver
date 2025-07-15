from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass
from enum import Enum
import asyncio
import logging
from datetime import datetime

from .base import BaseAgent, AgentResult, AgentContext, ValidationResult
from .memory import MemoryFabric
from .planning import StoryBlueprintAgent, ArcOutlineAgent, PlanningEvaluationAgent
from .creation import SummaryAgent, ContentAgent, GenericImproveAgent
from .validator import GenericValidatorAgent, WorldConsistencyValidatorAgent, VoiceConsistencyValidatorAgent, LogicValidatorAgent
from .memory_agents import WorldStateAgent, CharacterAgent, ForeshadowTrackerAgent, TimelineAgent, VoiceAgent
from .evaluation import ReaderEngagementAgent, StyleMonitorAgent, SimulatedReaderAgent
from ..services.llm_service import LLMService

logger = logging.getLogger(__name__)

class PipelineStage(Enum):
    """流水线阶段"""
    BLUEPRINT = "blueprint"
    ARC_OUTLINE = "arc_outline"
    CHAPTER_SUMMARY = "chapter_summary"
    CHAPTER_CONTENT = "chapter_content"
    VALIDATION = "validation"
    IMPROVEMENT = "improvement"
    MEMORY_UPDATE = "memory_update"
    EVALUATION = "evaluation"

@dataclass
class PipelineStep:
    """流水线步骤"""
    stage: PipelineStage
    agent: Optional[BaseAgent]
    required_inputs: List[str]
    outputs: List[str]
    parallel_allowed: bool = False
    max_retries: int = 3
    
class QualityGate:
    """质量闸门"""
    
    def __init__(self, name: str, validators: List[BaseAgent], threshold: float = 0.7):
        self.name = name
        self.validators = validators
        self.threshold = threshold
        self.logger = logging.getLogger(f"quality_gate.{name}")
    
    async def evaluate(self, content: Any, context: AgentContext) -> Dict[str, Any]:
        """评估内容质量"""
        results = {}
        scores = []
        
        for validator in self.validators:
            try:
                # 更新上下文以包含待校验内容
                context.additional_context = context.additional_context or {}
                context.additional_context['content_to_validate'] = content
                
                result = await validator.run(context)
                results[validator.name] = result
                
                if result.success and result.score is not None:
                    scores.append(result.score)
                    
            except Exception as e:
                self.logger.error(f"验证器 {validator.name} 执行失败: {e}")
                results[validator.name] = AgentResult(
                    success=False,
                    content=None,
                    feedback=f"验证器执行失败: {e}"
                )
        
        # 计算平均分数
        avg_score = sum(scores) / len(scores) if scores else 0.0
        passed = avg_score >= self.threshold
        
        return {
            "passed": passed,
            "average_score": avg_score,
            "threshold": self.threshold,
            "validator_results": results,
            "evaluated_at": datetime.now().isoformat()
        }

class PipelineOrchestrator:
    """流水线编排器"""
    
    def __init__(self, novel_id: int, llm_service: LLMService):
        self.novel_id = novel_id
        self.llm_service = llm_service
        self.memory_fabric = MemoryFabric(novel_id)
        self.agents: Dict[str, BaseAgent] = {}
        self.quality_gates: Dict[str, QualityGate] = {}
        self.pipeline_steps: List[PipelineStep] = []
        self.logger = logging.getLogger(f"orchestrator.{novel_id}")
        
        # 流水线状态
        self.current_stage = None
        self.execution_history: List[Dict[str, Any]] = []
        
        # 自动初始化所有代理
        self._initialize_agents()
        
        # 设置质量闸门
        self._setup_quality_gates()
        
        # 设置流水线
        self.setup_pipeline()
    
    def _initialize_agents(self):
        """初始化所有代理"""
        # 规划类代理
        self.register_agent(StoryBlueprintAgent(self.llm_service))
        self.register_agent(ArcOutlineAgent(self.llm_service))
        self.register_agent(PlanningEvaluationAgent(self.llm_service))
        
        # 创作类代理
        self.register_agent(SummaryAgent(self.llm_service))
        self.register_agent(ContentAgent(self.llm_service))
        self.register_agent(GenericImproveAgent(self.llm_service))
        
        # 校验类代理
        self.register_agent(GenericValidatorAgent(self.llm_service))
        self.register_agent(WorldConsistencyValidatorAgent(self.llm_service))
        self.register_agent(VoiceConsistencyValidatorAgent(self.llm_service))
        self.register_agent(LogicValidatorAgent(self.llm_service))
        
        # 记忆管理代理
        self.register_agent(WorldStateAgent(self.llm_service))
        self.register_agent(CharacterAgent(self.llm_service))
        self.register_agent(ForeshadowTrackerAgent(self.llm_service))
        self.register_agent(TimelineAgent(self.llm_service))
        self.register_agent(VoiceAgent(self.llm_service))
        
        # 评估类代理
        self.register_agent(ReaderEngagementAgent(self.llm_service))
        self.register_agent(StyleMonitorAgent(self.llm_service))
        self.register_agent(SimulatedReaderAgent(self.llm_service))
    
    def _setup_quality_gates(self):
        """设置质量闸门"""
        # 内容质量闸门
        content_gate = QualityGate(
            name="content_quality",
            validators=[
                self.agents["GenericValidatorAgent"],
                self.agents["LogicValidatorAgent"]
            ],
            threshold=0.7
        )
        self.register_quality_gate(content_gate)
        
        # 世界一致性闸门
        world_gate = QualityGate(
            name="world_consistency",
            validators=[
                self.agents["WorldConsistencyValidatorAgent"]
            ],
            threshold=0.8
        )
        self.register_quality_gate(world_gate)
        
        # 角色声音一致性闸门
        voice_gate = QualityGate(
            name="voice_consistency",
            validators=[
                self.agents["VoiceConsistencyValidatorAgent"]
            ],
            threshold=0.8
        )
        self.register_quality_gate(voice_gate)
        
        # 读者参与度闸门
        engagement_gate = QualityGate(
            name="reader_engagement",
            validators=[
                self.agents["ReaderEngagementAgent"]
            ],
            threshold=0.6
        )
        self.register_quality_gate(engagement_gate)
        
    def register_agent(self, agent: BaseAgent):
        """注册Agent"""
        self.agents[agent.name] = agent
        self.logger.info(f"注册Agent: {agent.name} ({agent.agent_type.value})")
    
    def register_quality_gate(self, gate: QualityGate):
        """注册质量闸门"""
        self.quality_gates[gate.name] = gate
        self.logger.info(f"注册质量闸门: {gate.name}")
    
    def setup_pipeline(self):
        """设置流水线步骤"""
        # 完整的AI Agent流水线
        
        self.pipeline_steps = [
            # 1. 生成卷蓝图
            PipelineStep(
                stage=PipelineStage.BLUEPRINT,
                agent=self.agents.get("StoryBlueprintAgent"),
                required_inputs=["novel_config"],
                outputs=["volume_blueprint"]
            ),
            
            # 2. 生成弧线大纲
            PipelineStep(
                stage=PipelineStage.ARC_OUTLINE,
                agent=self.agents.get("ArcOutlineAgent"),
                required_inputs=["volume_blueprint"],
                outputs=["arc_outline"]
            ),
            
            # 3. 生成章节摘要
            PipelineStep(
                stage=PipelineStage.CHAPTER_SUMMARY,
                agent=self.agents.get("SummaryAgent"),
                required_inputs=["arc_outline", "memory_context"],
                outputs=["chapter_summary"]
            ),
            
            # 4. 生成章节内容
            PipelineStep(
                stage=PipelineStage.CHAPTER_CONTENT,
                agent=self.agents.get("ContentAgent"),
                required_inputs=["chapter_summary", "memory_context"],
                outputs=["chapter_content"]
            ),
            
            # 5. 内容校验（并行）
            PipelineStep(
                stage=PipelineStage.VALIDATION,
                agent=None,  # 由质量闸门处理
                required_inputs=["chapter_content"],
                outputs=["validation_results"],
                parallel_allowed=True
            ),
            
            # 6. 内容改进（如果需要）
            PipelineStep(
                stage=PipelineStage.IMPROVEMENT,
                agent=self.agents.get("GenericImproveAgent"),
                required_inputs=["chapter_content", "validation_results"],
                outputs=["improved_content"]
            ),
            
            # 7. 记忆更新
            PipelineStep(
                stage=PipelineStage.MEMORY_UPDATE,
                agent=None,  # 由多个记忆代理处理
                required_inputs=["chapter_content"],
                outputs=["updated_memory"]
            ),
            
            # 8. 最终评估
            PipelineStep(
                stage=PipelineStage.EVALUATION,
                agent=self.agents.get("ReaderEngagementAgent"),
                required_inputs=["chapter_content"],
                outputs=["evaluation_results"]
            )
        ]
    
    def get_step_by_stage(self, stage: PipelineStage) -> Optional[PipelineStep]:
        """根据阶段获取步骤"""
        for step in self.pipeline_steps:
            if step.stage == stage:
                return step
        return None
    
    async def execute_pipeline_step(self, step: PipelineStep, context: AgentContext, inputs: Dict[str, Any]) -> AgentResult:
        """执行流水线步骤"""
        self.logger.info(f"执行流水线步骤: {step.stage.value}")
        
        if not step.agent:
            # 特殊步骤处理
            if step.stage == PipelineStage.VALIDATION:
                return await self._handle_validation_step(context, inputs)
            elif step.stage == PipelineStage.MEMORY_UPDATE:
                return await self._handle_memory_update_step(context, inputs)
            else:
                return AgentResult(
                    success=False,
                    content=None,
                    feedback=f"未找到Agent: {step.stage.value}"
                )
        
        # 检查必需输入
        missing_inputs = [inp for inp in step.required_inputs if inp not in inputs]
        if missing_inputs:
            return AgentResult(
                success=False,
                content=None,
                feedback=f"缺少必需输入: {missing_inputs}"
            )
        
        # 更新上下文
        context.additional_context = context.additional_context or {}
        context.additional_context.update(inputs)
        
        # 执行Agent
        result = await step.agent.run(context)
        
        # 记录执行历史
        self.execution_history.append({
            "stage": step.stage.value,
            "agent": step.agent.name if step.agent else "system",
            "success": result.success,
            "executed_at": datetime.now().isoformat(),
            "feedback": result.feedback
        })
        
        return result
    
    async def _handle_validation_step(self, context: AgentContext, inputs: Dict[str, Any]) -> AgentResult:
        """处理校验步骤"""
        content = inputs.get("chapter_content")
        if not content:
            return AgentResult(success=False, content=None, feedback="缺少章节内容")
        
        # 并行运行所有质量闸门
        validation_tasks = []
        for gate_name, gate in self.quality_gates.items():
            validation_tasks.append(gate.evaluate(content, context))
        
        validation_results = await asyncio.gather(*validation_tasks, return_exceptions=True)
        
        # 汇总结果
        all_results = {}
        overall_passed = True
        
        for gate_name, result in zip(self.quality_gates.keys(), validation_results):
            if isinstance(result, Exception):
                all_results[gate_name] = {"passed": False, "error": str(result)}
                overall_passed = False
            elif isinstance(result, dict):
                all_results[gate_name] = result
                if not result.get("passed", False):
                    overall_passed = False
            else:
                all_results[gate_name] = {"passed": False, "error": "Invalid result type"}
                overall_passed = False
        
        return AgentResult(
            success=True,
            content={
                "overall_passed": overall_passed,
                "gate_results": all_results
            },
            feedback="校验完成" if overall_passed else "校验未通过"
        )
    
    async def _handle_memory_update_step(self, context: AgentContext, inputs: Dict[str, Any]) -> AgentResult:
        """处理记忆更新步骤"""
        content = inputs.get("chapter_content")
        if not content:
            return AgentResult(success=False, content=None, feedback="缺少章节内容")
        
        # 并行更新所有记忆层
        memory_agents = [
            "WorldStateAgent",
            "CharacterAgent", 
            "ForeshadowTrackerAgent",
            "TimelineAgent",
            "VoiceAgent"
        ]
        
        update_tasks = []
        for agent_name in memory_agents:
            agent = self.agents.get(agent_name)
            if agent:
                # 设置更新操作
                update_context = AgentContext(
                    novel_id=context.novel_id,
                    current_volume=context.current_volume,
                    current_arc=context.current_arc,
                    current_chapter=context.current_chapter,
                    additional_context={
                        "operation": "update",
                        "new_content": content
                    }
                )
                update_tasks.append(agent.run(update_context))
        
        memory_results = await asyncio.gather(*update_tasks, return_exceptions=True)
        
        # 汇总结果
        all_results = {}
        overall_success = True
        
        for agent_name, result in zip(memory_agents, memory_results):
            if isinstance(result, Exception):
                all_results[agent_name] = {"success": False, "error": str(result)}
                overall_success = False
            elif result is not None and hasattr(result, 'success') and hasattr(result, 'feedback'):
                all_results[agent_name] = {
                    "success": result.success,
                    "feedback": result.feedback
                }
                if not result.success:
                    overall_success = False
            else:
                all_results[agent_name] = {"success": False, "error": "Invalid result type"}
                overall_success = False
        
        return AgentResult(
            success=overall_success,
            content=all_results,
            feedback="记忆更新完成" if overall_success else "记忆更新部分失败"
        )
    
    async def run_quality_gate(self, gate_name: str, content: Any, context: AgentContext) -> Dict[str, Any]:
        """运行质量闸门"""
        if gate_name not in self.quality_gates:
            raise ValueError(f"未找到质量闸门: {gate_name}")
        
        gate = self.quality_gates[gate_name]
        return await gate.evaluate(content, context)
    
    async def generate_chapter_with_quality_loop(self, context: AgentContext, **kwargs) -> AgentResult:
        """生成章节的完整质量闭环"""
        max_iterations = 3
        current_iteration = 0
        
        while current_iteration < max_iterations:
            self.logger.info(f"开始第 {current_iteration + 1} 次质量闭环")
            
            # 执行完整的流水线
            pipeline_result = await self.execute_full_pipeline(context, **kwargs)
            
            if pipeline_result.success:
                validation_results = pipeline_result.content.get("validation_results", {})
                
                # 检查是否通过所有质量闸门
                if validation_results.get("overall_passed", False):
                    self.logger.info("章节生成成功通过所有质量闸门")
                    return pipeline_result
                else:
                    self.logger.info("质量闸门未通过，开始改进")
                    # 继续下一次迭代进行改进
                    current_iteration += 1
            else:
                self.logger.error(f"流水线执行失败: {pipeline_result.feedback}")
                return pipeline_result
        
        # 达到最大迭代次数
        self.logger.warning("达到最大迭代次数，返回最后一次结果")
        return pipeline_result
    
    async def execute_full_pipeline(self, context: AgentContext, **kwargs) -> AgentResult:
        """执行完整的流水线"""
        pipeline_data = kwargs.copy()
        
        for step in self.pipeline_steps:
            result = await self.execute_pipeline_step(step, context, pipeline_data)
            
            if not result.success:
                return result
            
            # 将结果添加到流水线数据中
            for output in step.outputs:
                if output in ["chapter_summary", "chapter_content", "validation_results", "improved_content", "updated_memory", "evaluation_results"]:
                    pipeline_data[output] = result.content
        
        return AgentResult(
            success=True,
            content=pipeline_data,
            feedback="完整流水线执行成功"
        )
    
    def get_pipeline_status(self) -> Dict[str, Any]:
        """获取流水线状态"""
        # 计算进度
        total_stages = len(self.pipeline_steps)
        completed_stages = len([h for h in self.execution_history if h.get("success")])
        progress = completed_stages / total_stages if total_stages > 0 else 0.0
        
        # 获取已完成和剩余的阶段
        completed_stage_names = [h.get("stage") for h in self.execution_history if h.get("success")]
        all_stage_names = [step.stage.value for step in self.pipeline_steps]
        remaining_stages = [stage for stage in all_stage_names if stage not in completed_stage_names]
        
        # 确定当前状态
        current_status = "idle"
        if self.current_stage:
            current_status = "running"
        elif len(self.execution_history) > 0:
            last_execution = self.execution_history[-1]
            if last_execution.get("success"):
                current_status = "completed" if progress >= 1.0 else "idle"
            else:
                current_status = "failed"
        
        return {
            "novel_id": self.novel_id,
            "status": current_status,
            "current_stage": self.current_stage.value if self.current_stage else None,
            "progress": progress,
            "stages_completed": completed_stage_names,
            "stages_remaining": remaining_stages,
            "error_message": None,
            "execution_history": self.execution_history[-10:],  # 最近10条记录
            "started_at": self.execution_history[0].get("executed_at") if self.execution_history else None,
            "registered_agents": list(self.agents.keys()),
            "quality_gates": list(self.quality_gates.keys()),
            "pipeline_steps": [step.stage.value for step in self.pipeline_steps]
        } 