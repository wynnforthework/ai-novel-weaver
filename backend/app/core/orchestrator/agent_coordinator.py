from typing import Dict, List, Any, Optional, Tuple, Callable
import logging
import json
import asyncio
from enum import Enum
from dataclasses import dataclass
from datetime import datetime

from ...db.models.novel import Novel, Volume, Arc, Chapter
from ..memory.memory_manager import MemoryManager
from ..agents.blueprint import StoryBlueprintAgent
from ..agents.arc import ArcOutlineAgent
from ..agents.summary import SummaryAgent
from ..agents.content import ContentAgent
from ..agents.world_state import WorldStateAgent
from ..agents.character import CharacterAgent
from ..agents.analysis import NovelAnalysisAgent
from ..agents.planning import PlanningEvaluationAgent
from ..agents.improve import GenericImproveAgent
from ..agents.config_architect import ConfigArchitectAgent
from ..agents.config_updater import ConfigUpdaterAgent
from ..validators.world_consistency import WorldConsistencyValidator
from ..validators.voice_consistency import VoiceConsistencyValidator
from ..validators.logic_validator import LogicValidator
from ..validators.generic_validator import GenericValidator
from ..agents.timeline import TimelineAgent
from ..agents.foreshadow import ForeshadowTrackerAgent
from ..agents.voice import VoiceAgent
from ..agents.reader_engagement import ReaderEngagementAgent
from ..agents.style_monitor import StyleMonitorAgent
from ..agents.simulated_reader import SimulatedReaderAgent
from ...services.llm_service import LLMService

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
    agent_name: Optional[str]
    required_inputs: List[str]
    outputs: List[str]
    parallel_allowed: bool = False
    max_retries: int = 3


@dataclass
class AgentResult:
    """代理执行结果"""
    success: bool
    content: Any
    feedback: str
    score: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None


class QualityGate:
    """质量闸门"""
    
    def __init__(self, name: str, validators: List[str], threshold: float = 0.7):
        self.name = name
        self.validators = validators  # 验证器名称列表
        self.threshold = threshold
        self.logger = logging.getLogger(f"quality_gate.{name}")
    
    async def evaluate(self, content: Any, coordinator: 'AgentCoordinator') -> Dict[str, Any]:
        """评估内容质量"""
        results = {}
        scores = []
        
        for validator_name in self.validators:
            try:
                validator = getattr(coordinator, validator_name, None)
                if validator:
                    # 执行验证器
                    if hasattr(validator, 'validate'):
                        result = await validator.validate(content)
                    else:
                        # 如果是普通代理，使用execute方法
                        result = validator.execute(content)
                    
                    # 包装结果
                    if isinstance(result, dict):
                        agent_result = AgentResult(
                            success=result.get('success', True),
                            content=result,
                            feedback=result.get('feedback', ''),
                            score=result.get('score', 0.8)
                        )
                    else:
                        agent_result = AgentResult(
                            success=True,
                            content=result,
                            feedback='验证完成',
                            score=0.8
                        )
                    
                    results[validator_name] = agent_result
                    if agent_result.score is not None:
                        scores.append(agent_result.score)
                        
            except Exception as e:
                self.logger.error(f"验证器 {validator_name} 执行失败: {e}")
                results[validator_name] = AgentResult(
                    success=False,
                    content=None,
                    feedback=f"验证器执行失败: {e}",
                    score=0.0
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
    
class AgentCoordinator:
    """
    智能体协调器，负责协调各个智能体的工作，确保信息流动和任务分配的合理性。
    作为创作管道的中央控制器，管理从创意构思到内容改进的整个流程。
    """
    
    def __init__(self, llm_service: LLMService, novel_id: int):
        """初始化协调器"""
        self.llm_service = llm_service
        self.novel_id = novel_id
        self.memory_manager = MemoryManager(novel_id)
        
        # 流水线状态
        self.current_stage = None
        self.execution_history: List[Dict[str, Any]] = []
        self.pipeline_steps: List[PipelineStep] = []
        self.quality_gates: Dict[str, QualityGate] = {}
        
        # 初始化所有智能体
        self._initialize_agents()
        
        # 设置质量闸门
        self._setup_quality_gates()
        
        # 设置流水线
        self._setup_pipeline()
    
    def _initialize_agents(self):
        """初始化所有智能体"""
        # 规划类代理
        self.blueprint_agent = StoryBlueprintAgent(self.llm_service)
        self.arc_agent = ArcOutlineAgent(self.llm_service)
        self.planning_agent = PlanningEvaluationAgent(self.llm_service)
        
        # 创作类代理
        self.summary_agent = SummaryAgent(self.llm_service)
        self.content_agent = ContentAgent(self.llm_service)
        self.improve_agent = GenericImproveAgent(self.llm_service)
        
        # 校验类代理
        self.generic_validator = GenericValidator(self.llm_service)
        self.world_consistency_validator = WorldConsistencyValidator(self.llm_service)
        self.voice_consistency_validator = VoiceConsistencyValidator(self.llm_service)
        self.logic_validator = LogicValidator(self.llm_service)
        
        # 记忆管理代理
        self.world_state_agent = WorldStateAgent(self.llm_service)
        self.character_agent = CharacterAgent(self.llm_service)
        self.timeline_agent = TimelineAgent(self.llm_service)
        self.foreshadow_agent = ForeshadowTrackerAgent(self.llm_service)
        self.voice_agent = VoiceAgent(self.llm_service)
        
        # 评估类代理
        self.reader_engagement_agent = ReaderEngagementAgent(self.llm_service)
        self.style_monitor_agent = StyleMonitorAgent(self.llm_service)
        self.simulated_reader_agent = SimulatedReaderAgent(self.llm_service)
        self.analysis_agent = NovelAnalysisAgent(self.llm_service)
        
        # 配置类代理
        self.config_architect = ConfigArchitectAgent(self.llm_service)
        self.config_updater = ConfigUpdaterAgent(self.llm_service)
    
    def _setup_quality_gates(self):
        """设置质量闸门"""
        # 内容质量闸门
        content_gate = QualityGate(
            name="content_quality",
            validators=["generic_validator", "logic_validator"],
            threshold=0.7
        )
        self.quality_gates[content_gate.name] = content_gate
        
        # 世界一致性闸门
        world_gate = QualityGate(
            name="world_consistency",
            validators=["world_consistency_validator"],
            threshold=0.8
        )
        self.quality_gates[world_gate.name] = world_gate
        
        # 角色声音一致性闸门
        voice_gate = QualityGate(
            name="voice_consistency",
            validators=["voice_consistency_validator"],
            threshold=0.8
        )
        self.quality_gates[voice_gate.name] = voice_gate
        
        # 读者参与度闸门
        engagement_gate = QualityGate(
            name="reader_engagement",
            validators=["reader_engagement_agent"],
            threshold=0.6
        )
        self.quality_gates[engagement_gate.name] = engagement_gate
    
    def _setup_pipeline(self):
        """设置流水线步骤"""
        self.pipeline_steps = [
            # 1. 生成故事蓝图
            PipelineStep(
                stage=PipelineStage.BLUEPRINT,
                agent_name="blueprint_agent",
                required_inputs=["concept", "config"],
                outputs=["blueprint"]
            ),
            
            # 2. 生成弧线大纲
            PipelineStep(
                stage=PipelineStage.ARC_OUTLINE,
                agent_name="arc_agent",
                required_inputs=["blueprint"],
                outputs=["arc_outline"]
            ),
            
            # 3. 生成章节摘要
            PipelineStep(
                stage=PipelineStage.CHAPTER_SUMMARY,
                agent_name="summary_agent",
                required_inputs=["arc_outline", "memory_context"],
                outputs=["chapter_summary"]
            ),
            
            # 4. 生成章节内容
            PipelineStep(
                stage=PipelineStage.CHAPTER_CONTENT,
                agent_name="content_agent",
                required_inputs=["chapter_summary", "memory_context"],
                outputs=["chapter_content"]
            ),
            
            # 5. 内容校验（并行）
            PipelineStep(
                stage=PipelineStage.VALIDATION,
                agent_name=None,  # 由质量闸门处理
                required_inputs=["chapter_content"],
                outputs=["validation_results"],
                parallel_allowed=True
            ),
            
            # 6. 内容改进（如果需要）
            PipelineStep(
                stage=PipelineStage.IMPROVEMENT,
                agent_name="improve_agent",
                required_inputs=["chapter_content", "validation_results"],
                outputs=["improved_content"]
            ),
            
            # 7. 记忆更新
            PipelineStep(
                stage=PipelineStage.MEMORY_UPDATE,
                agent_name=None,  # 由多个记忆代理处理
                required_inputs=["chapter_content"],
                outputs=["updated_memory"]
            ),
            
            # 8. 最终评估
            PipelineStep(
                stage=PipelineStage.EVALUATION,
                agent_name="reader_engagement_agent",
                required_inputs=["chapter_content"],
                outputs=["evaluation_results"]
            )
        ]
    
    def initialize_novel(self, concept: str, initial_config: Dict, db=None) -> Dict:
        """
        初始化小说创作过程
        
        Args:
            concept: 小说的核心概念
            initial_config: 初始配置
            db: 数据库会话（可选）
            
        Returns:
            包含初始化结果的字典
        """
        logger.info(f"Initializing novel with concept: {concept}")
        
        # 步骤1: 使用ConfigArchitectAgent创建基础配置
        config_response = self.config_architect.execute(f"创建一本基于以下概念的小说配置：{concept}", initial_config)
        
        # 步骤2: 使用StoryBlueprintAgent生成故事蓝图
        blueprint = self.blueprint_agent.execute(concept)
        
        # 步骤3: 将故事蓝图保存到记忆管理器
        try:
            # 尝试解析蓝图为结构化数据
            # 注意：实际实现中可能需要更复杂的解析逻辑
            self.memory_manager.set_story_blueprint({"full_blueprint": blueprint})
        except Exception as e:
            logger.error(f"Error parsing blueprint: {e}")
            self.memory_manager.set_story_blueprint({"raw_blueprint": blueprint})
        
        # 步骤4: 保存记忆状态
        if db:
            self.memory_manager.save_to_db(db)
        
        return {
            "status": "success",
            "message": "Novel initialized successfully",
            "blueprint": blueprint,
            "config": config_response
        }
    
    def plan_next_step(self, novel: Novel) -> str:
        """
        规划下一步创作行动
        
        Args:
            novel: 小说对象
            
        Returns:
            下一步行动的决策
        """
        logger.info(f"Planning next step for novel: {novel.title}")
        
        # 使用PlanningEvaluationAgent决定下一步行动
        decision = self.planning_agent.execute(novel)
        
        return decision
    
    def create_arc_outline(self, volume: Volume) -> str:
        """
        创建情节弧线大纲
        
        Args:
            volume: 卷对象
            
        Returns:
            情节弧线大纲
        """
        logger.info(f"Creating arc outline for volume: {volume.title}")
        
        # 获取用于情节弧线规划的上下文
        context = self.memory_manager.get_context_for_arc_planning(volume.id)
        
        # 使用ArcOutlineAgent创建情节弧线大纲
        arc_outline = self.arc_agent.execute(context["volume_blueprint"], json.dumps(context))
        
        # 将情节弧线大纲保存到记忆管理器
        self.memory_manager.set_arc_outline(arc_outline)
        
        return arc_outline
    
    def create_chapter(self, arc: Arc, language: str, word_count_min: int, word_count_max: int) -> Dict:
        """
        创建章节
        
        Args:
            arc: 情节弧线对象
            language: 语言
            word_count_min: 最小字数
            word_count_max: 最大字数
            
        Returns:
            包含章节内容的字典
        """
        logger.info(f"Creating chapter for arc: {arc.title}")
        
        # 步骤1: 获取用于章节创作的上下文
        context = self.memory_manager.get_context_for_chapter_creation()
        context_str = json.dumps(context)
        
        # 步骤2: 使用SummaryAgent生成章节大纲
        chapter_summary = self.summary_agent.execute(self.memory_manager.current_arc_outline, context_str)
        
        # 步骤3: 使用ContentAgent创建章节内容
        chapter_content = self.content_agent.execute(chapter_summary, context_str, language, word_count_min, word_count_max, None)
        
        # 解析章节内容
        from ...utils.json_utils import safe_extract_json_with_fallback
        
        fallback_data = {
            "title": "生成失败",
            "summary": chapter_summary,
            "content": "章节内容生成失败，请重试。"
        }
        
        chapter_data = safe_extract_json_with_fallback(chapter_content, fallback_data)
        
        # 步骤4: 将章节摘要添加到记忆管理器
        self.memory_manager.add_chapter_summary(-1, chapter_data.get("title", "未命名章节"), chapter_data.get("summary", chapter_summary))
        
        return chapter_data
    
    def analyze_chapter(self, chapter: Chapter, db=None) -> Dict:
        """
        分析章节，提取世界状态和角色信息
        
        Args:
            chapter: 章节对象
            db: 数据库会话（可选）
            
        Returns:
            分析结果
        """
        logger.info(f"Analyzing chapter: {chapter.title}")
        
        # 步骤1: 使用WorldStateAgent提取世界状态
        world_state = self.world_state_agent.execute(chapter)
        
        # 步骤2: 使用CharacterAgent提取角色信息
        # 获取现有角色列表
        existing_characters = list(self.memory_manager.characters.keys())
        character_updates = self.character_agent.execute(chapter, existing_characters)
        
        # 步骤3: 更新记忆管理器
        self.memory_manager.update_world_state(world_state)
        self.memory_manager.update_character_info(character_updates)
        
        # 步骤4: 保存记忆状态
        if db:
            self.memory_manager.save_to_db(db)
        
        return {
            "world_state_updates": world_state,
            "character_updates": character_updates
        }
    
    def create_chapter_with_coordinator(self, chapter:Chapter,novel: Novel, auto_create_content: bool = True) -> Dict:
        """
        使用协调器创建章节（包括大纲和内容）
        
        Args:
            chapter: 章节对象
            auto_create_content: 是否自动创建正文内容
            
        Returns:
            创建结果
        """
        logger.info(f"Creating chapter with coordinator: {chapter.title}")
        
        try:
            # 获取章节创作上下文
            context = self.memory_manager.get_context_for_chapter_creation()
            context_str = json.dumps(context)
            
            # 步骤1: 生成章节大纲
            if not chapter.summary or len(chapter.summary.strip()) < 10:
                chapter_summary = self.summary_agent.execute(
                    self.memory_manager.current_arc_outline or "继续故事发展", 
                    context_str
                )
                chapter.summary = chapter_summary
            
            # 步骤2: 生成章节标题（如果没有）
            if not chapter.title or chapter.title.strip() == "":
                # 从大纲中提取标题或生成默认标题
                chapter.title = f"第{len(context.get('previous_chapters', [])) + 1}章"
            
            # 步骤3: 生成章节内容（如果需要）
            if auto_create_content and (not chapter.content or len(chapter.content.strip()) < 10):
                chapter_content = self.content_agent.execute(
                    chapter.summary,
                    context_str,
                    language="Chinese",
                    word_count_min=1000,
                    word_count_max=10000,
                    existing_title=chapter.title
                )
    
    def create_chapter(self, arc: Arc, language: str, word_count_min: int, word_count_max: int) -> Dict:
        """
        创建章节
        
        Args:
            arc: 情节弧线对象
            language: 语言
            word_count_min: 最小字数
            word_count_max: 最大字数
            
        Returns:
            包含章节内容的字典
        """
        logger.info(f"Creating chapter for arc: {arc.title}")
        
        # 步骤1: 获取用于章节创作的上下文
        context = self.memory_manager.get_context_for_chapter_creation()
        context_str = json.dumps(context)
        
        # 步骤2: 使用SummaryAgent生成章节大纲
        chapter_summary = self.summary_agent.execute(self.memory_manager.current_arc_outline, context_str)
        
        # 步骤3: 使用ContentAgent创建章节内容
        chapter_content = self.content_agent.execute(chapter_summary, context_str, language, word_count_min, word_count_max, None)
        
        # 解析章节内容
        from ...utils.json_utils import safe_extract_json_with_fallback
        
        fallback_data = {
            "title": "生成失败",
            "summary": chapter_summary,
            "content": "章节内容生成失败，请重试。"
        }
        
        chapter_data = safe_extract_json_with_fallback(chapter_content, fallback_data)
        
        # 步骤4: 将章节摘要添加到记忆管理器
        self.memory_manager.add_chapter_summary(-1, chapter_data.get("title", "未命名章节"), chapter_data.get("summary", chapter_summary))
        
        return chapter_data
    
                # 尝试解析内容
                from ...utils.json_utils import safe_extract_json_with_fallback
                
                if isinstance(chapter_content, str) and chapter_content.startswith('{'):
                    fallback_data = {"content": chapter_content}
                    content_data = safe_extract_json_with_fallback(chapter_content, fallback_data)
                    chapter.content = content_data.get('content', chapter_content)
                else:
                    chapter.content = chapter_content
            
            # 步骤4: 更新记忆管理器
            self.memory_manager.add_chapter_summary(
                chapter.id, 
                chapter.title, 
                chapter.summary
            )
            
            # 步骤5: 分析章节内容更新世界状态和角色信息
            if chapter.content:
                self.analyze_chapter(chapter)
            
            return {
                "status": "success",
                "chapter": {
                    "title": chapter.title,
                    "summary": chapter.summary,
                    "content": chapter.content if auto_create_content else ""
                }
            }
            
        except Exception as e:
            logger.error(f"Error creating chapter with coordinator: {e}")
            return {
                "status": "error",
                "message": str(e)
            }
    
    def auto_create_novel_section(self, novel: Novel, target_chapters: int) -> Dict:
        """
        自动创建小说章节结构
        
        Args:
            novel: 小说对象
            target_chapters: 目标章节数
            
        Returns:
            创建结果
        """
        logger.info(f"Auto creating novel sections for {target_chapters} chapters")
        
        try:
            # 获取当前章节数
            current_chapters = sum(len(arc.chapters) for volume in novel.volumes for arc in volume.arcs)
            
            if current_chapters >= target_chapters:
                return {
                    "status": "success",
                    "message": f"已有 {current_chapters} 章节，无需创建更多"
                }
            
            # 计算需要创建的章节数
            chapters_to_create = target_chapters - current_chapters
            
            # 使用规划智能体决定如何分配章节
            planning_result = self.planning_agent.execute(novel)
            
            # 为现有的弧线创建章节
            created_chapters = 0
            for volume in novel.volumes:
                for arc in volume.arcs:
                    if created_chapters >= chapters_to_create:
                        break
                    
                    # 为每个弧线创建一些章节
                    chapters_for_arc = min(5, chapters_to_create - created_chapters)
                    
                    for i in range(chapters_for_arc):
                        # 创建空章节对象，后续会被填充
                        from ...db.models.novel import Chapter as ChapterORM
                        new_chapter = ChapterORM(
                            title=f"第{current_chapters + created_chapters + 1}章",
                            summary="",
                            content="",
                            arc_id=arc.id
                        )
                        arc.chapters.append(new_chapter)
                        created_chapters += 1
                        
                        if created_chapters >= chapters_to_create:
                            break
                
                if created_chapters >= chapters_to_create:
                    break
            
            return {
                "status": "success",
                "message": f"成功创建 {created_chapters} 个章节结构",
                "created_chapters": created_chapters
            }
            
        except Exception as e:
            logger.error(f"Error auto creating novel sections: {e}")
            return {
                "status": "error",
                "message": str(e)
            }

    def analyze_novel_quality(self, novel: Novel) -> Dict:
        """
        分析小说质量
        
        Args:
            novel: 小说对象
            
        Returns:
            质量分析结果
        """
        logger.info(f"Analyzing novel quality: {novel.title}")
        
        # 使用NovelAnalysisAgent分析小说质量
        analysis_result = self.analysis_agent.execute(novel)
        
        # 更新记忆管理器中的质量指标
        self.memory_manager.update_quality_metrics(analysis_result)
        
        return analysis_result
    
    def improve_chapter(self, chapter: Chapter, feedback: List[str], language: str, word_count_min: int, word_count_max: int) -> str:
        """
        改进章节内容
        
        Args:
            chapter: 章节对象
            feedback: 反馈列表
            language: 语言
            word_count_min: 最小字数
            word_count_max: 最大字数
            
        Returns:
            改进后的章节内容
        """
        logger.info(f"Improving chapter: {chapter.title}")
        
        # 使用GenericImproveAgent改进章节内容
        improved_content = self.improve_agent.execute(chapter.content, chapter.summary, feedback, language, word_count_min, word_count_max)
        
        return improved_content
    
    def update_config(self, prompt: str, current_config: str) -> Dict:
        """
        更新小说配置
        
        Args:
            prompt: 更新指令
            current_config: 当前配置
            
        Returns:
            更新结果
        """
        logger.info(f"Updating config with prompt: {prompt}")
        
        # 使用ConfigUpdaterAgent更新配置
        update_result = self.config_updater.execute(prompt, current_config)
        
        return update_result
    
    async def auto_create_novel(self, concept: str, config: Dict, target_chapters: int = 3) -> Dict:
        """
        自动创建小说（简化版，用于演示）
        
        Args:
            concept: 小说概念
            config: 小说配置
            target_chapters: 目标章节数
            
        Returns:
            创建结果
        """
        logger.info(f"Auto-creating novel with concept: {concept}, target chapters: {target_chapters}")
        
        # 步骤1: 初始化小说
        init_result = self.initialize_novel(concept, config)
        
        # 提取配置信息
        language = config.get("language", "Chinese")
        word_count_min = config.get("word_count_min", 1000)
        word_count_max = config.get("word_count_max", 3000)
        
        # 步骤2: 创建第一个情节弧线
        # 注意：在实际实现中，这里应该创建Volume对象
        mock_volume = type('obj', (object,), {
            'id': 1,
            'title': '第一卷'
        })
        
        arc_outline = self.create_arc_outline(mock_volume)
        
        # 步骤3: 创建指定数量的章节
        chapters = []
        
        # 注意：在实际实现中，这里应该创建Arc对象
        mock_arc = type('obj', (object,), {
            'id': 1,
            'title': '第一个情节弧线'
        })
        
        # 创建模拟Novel对象
        mock_novel = type('obj', (object,), {
            'id': 1,
            'title': '自动生成的小说',
            'concept': concept,
            'volumes': [mock_volume],
            'language': language
        })
        
        for i in range(target_chapters):
            # 创建模拟Chapter对象
            mock_chapter = type('obj', (object,), {
                'id': i + 1,
                'title': f"第{i+1}章",
                'content': "",
                'summary': ""
            })
            
            # 使用流水线模式创建章节
            pipeline_result = await self.create_chapter_with_pipeline(
                mock_chapter, 
                mock_novel, 
                language=language,
                word_count_min=word_count_min,
                word_count_max=word_count_max
            )
            
            if pipeline_result["status"] == "success":
                chapter_data = pipeline_result["chapter"]
                
                # 更新模拟章节对象
                mock_chapter.title = chapter_data.get("title", f"第{i+1}章")
                mock_chapter.content = chapter_data.get("content", "")
                mock_chapter.summary = chapter_data.get("summary", "")
                
                # 分析章节（如果还没有在流水线中完成）
                analysis = self.analyze_chapter(mock_chapter)
                
                chapters.append({
                    "chapter_data": chapter_data,
                    "analysis": analysis,
                    "pipeline_result": pipeline_result.get("pipeline_result", {}),
                    "quality_passed": pipeline_result.get("quality_passed", False)
                })
            else:
                # 如果流水线创建失败，记录错误
                logger.error(f"流水线创建第{i+1}章失败: {pipeline_result.get('message', 'Unknown error')}")
                chapters.append({
                    "chapter_data": {
                        "title": f"第{i+1}章 (创建失败)",
                        "content": "",
                        "summary": ""
                    },
                    "analysis": {},
                    "pipeline_result": pipeline_result,
                    "quality_passed": False,
                    "error": pipeline_result.get("message", "Unknown error")
                })
        
        # 步骤4: 分析整体质量
        # 注意：在实际实现中，这里应该使用真实的Novel对象
        mock_novel = type('obj', (object,), {
            'id': 1,
            'title': '自动生成的小说',
            'volumes': [mock_volume],
            'language': language
        })
        
        # 步骤4: 整体质量分析（汇总各章节质量并进行全局分析）
        chapter_quality_scores = []
        total_quality_passed = 0
        
        for chapter_info in chapters:
            if chapter_info.get("quality_passed", False):
                total_quality_passed += 1
            
            # 从流水线结果中提取质量分数
            pipeline_result = chapter_info.get("pipeline_result", {})
            validation_results = pipeline_result.get("validation_results", {})
            if isinstance(validation_results, dict):
                avg_score = validation_results.get("average_score", 0.0)
                chapter_quality_scores.append(avg_score)
        
        # 计算整体质量指标
        overall_chapter_quality = sum(chapter_quality_scores) / len(chapter_quality_scores) if chapter_quality_scores else 0.0
        quality_pass_rate = total_quality_passed / len(chapters) if chapters else 0.0
        
        # 只有在需要更详细的全局分析时才调用 analyze_novel_quality
        detailed_analysis = None
        if overall_chapter_quality < 0.8 or quality_pass_rate < 0.8:
            logger.info("整体质量较低，进行详细的全局质量分析")
            detailed_analysis = self.analyze_novel_quality(mock_novel)
        else:
            logger.info("各章节质量良好，跳过详细的全局分析")
        
        return {
            "initialization": init_result,
            "arc_outline": arc_outline,
            "chapters": chapters,
            "quality_summary": {
                "overall_chapter_quality": overall_chapter_quality,
                "quality_pass_rate": quality_pass_rate,
                "total_chapters": len(chapters),
                "chapters_passed": total_quality_passed,
                "individual_scores": chapter_quality_scores
            },
            "detailed_analysis": detailed_analysis,
            "recommendations": self._generate_novel_recommendations(chapters, overall_chapter_quality, quality_pass_rate)
        }


    # ==================== 流水线执行方法 ====================
    
    async def execute_pipeline_step(self, step: PipelineStep, inputs: Dict[str, Any]) -> AgentResult:
        """执行流水线步骤"""
        logger.info(f"执行流水线步骤: {step.stage.value}")
        
        if not step.agent_name:
            # 特殊步骤处理
            if step.stage == PipelineStage.VALIDATION:
                return await self._handle_validation_step(inputs)
            elif step.stage == PipelineStage.MEMORY_UPDATE:
                return await self._handle_memory_update_step(inputs)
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
        
        # 获取代理
        agent = getattr(self, step.agent_name, None)
        if not agent:
            return AgentResult(
                success=False,
                content=None,
                feedback=f"未找到代理: {step.agent_name}"
            )
        
        # 执行代理
        try:
            if step.stage == PipelineStage.BLUEPRINT:
                result = agent.execute(inputs.get("concept", ""))
            elif step.stage == PipelineStage.ARC_OUTLINE:
                result = agent.execute(inputs.get("blueprint", ""), json.dumps(inputs.get("memory_context", {})))
            elif step.stage == PipelineStage.CHAPTER_SUMMARY:
                result = agent.execute(inputs.get("arc_outline", ""), json.dumps(inputs.get("memory_context", {})))
            elif step.stage == PipelineStage.CHAPTER_CONTENT:
                result = agent.execute(
                    inputs.get("chapter_summary", ""),
                    json.dumps(inputs.get("memory_context", {})),
                    inputs.get("language", "Chinese"),
                    inputs.get("word_count_min", 1000),
                    inputs.get("word_count_max", 3000),
                    inputs.get("existing_title")
                )
            elif step.stage == PipelineStage.IMPROVEMENT:
                result = agent.execute(
                    inputs.get("chapter_content", ""),
                    inputs.get("chapter_summary", ""),
                    inputs.get("feedback", []),
                    inputs.get("language", "Chinese"),
                    inputs.get("word_count_min", 1000),
                    inputs.get("word_count_max", 3000)
                )
            elif step.stage == PipelineStage.EVALUATION:
                result = agent.execute(inputs.get("chapter_content", ""))
            else:
                result = agent.execute(inputs)
            
            # 记录执行历史
            self.execution_history.append({
                "stage": step.stage.value,
                "agent": step.agent_name,
                "success": True,
                "executed_at": datetime.now().isoformat(),
                "feedback": "执行成功"
            })
            
            return AgentResult(
                success=True,
                content=result,
                feedback="执行成功"
            )
            
        except Exception as e:
            logger.error(f"执行代理 {step.agent_name} 失败: {e}")
            
            # 记录执行历史
            self.execution_history.append({
                "stage": step.stage.value,
                "agent": step.agent_name,
                "success": False,
                "executed_at": datetime.now().isoformat(),
                "feedback": str(e)
            })
            
            return AgentResult(
                success=False,
                content=None,
                feedback=str(e)
            )
    
    async def _handle_validation_step(self, inputs: Dict[str, Any]) -> AgentResult:
        """处理校验步骤"""
        content = inputs.get("chapter_content")
        if not content:
            return AgentResult(success=False, content=None, feedback="缺少章节内容")
        
        # 并行运行所有质量闸门
        validation_tasks = []
        for gate_name, gate in self.quality_gates.items():
            validation_tasks.append(gate.evaluate(content, self))
        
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
    
    async def _handle_memory_update_step(self, inputs: Dict[str, Any]) -> AgentResult:
        """处理记忆更新步骤"""
        content = inputs.get("chapter_content")
        if not content:
            return AgentResult(success=False, content=None, feedback="缺少章节内容")
        
        # 并行更新所有记忆层
        memory_agents = [
            "world_state_agent",
            "character_agent", 
            "timeline_agent",
            "foreshadow_agent",
            "voice_agent"
        ]
        
        update_tasks = []
        for agent_name in memory_agents:
            agent = getattr(self, agent_name, None)
            if agent:
                try:
                    # 创建模拟章节对象
                    mock_chapter = type('obj', (object,), {
                        'content': content,
                        'title': inputs.get('title', '未命名章节'),
                        'summary': inputs.get('chapter_summary', '')
                    })
                    
                    if agent_name == "character_agent":
                        existing_characters = list(self.memory_manager.characters.keys())
                        task = asyncio.create_task(asyncio.to_thread(agent.execute, mock_chapter, existing_characters))
                    else:
                        task = asyncio.create_task(asyncio.to_thread(agent.execute, mock_chapter))
                    
                    update_tasks.append((agent_name, task))
                except Exception as e:
                    logger.error(f"创建记忆更新任务失败 {agent_name}: {e}")
        
        # 等待所有任务完成
        all_results = {}
        overall_success = True
        
        for agent_name, task in update_tasks:
            try:
                result = await task
                all_results[agent_name] = {
                    "success": True,
                    "result": result,
                    "feedback": "更新成功"
                }
                
                # 更新记忆管理器
                if agent_name == "world_state_agent":
                    self.memory_manager.update_world_state(result)
                elif agent_name == "character_agent":
                    self.memory_manager.update_character_info(result)
                    
            except Exception as e:
                logger.error(f"记忆更新失败 {agent_name}: {e}")
                all_results[agent_name] = {
                    "success": False,
                    "error": str(e),
                    "feedback": f"更新失败: {e}"
                }
                overall_success = False
        
        return AgentResult(
            success=overall_success,
            content=all_results,
            feedback="记忆更新完成" if overall_success else "记忆更新部分失败"
        )
    
    async def run_quality_gate(self, gate_name: str, content: Any) -> Dict[str, Any]:
        """运行质量闸门"""
        if gate_name not in self.quality_gates:
            raise ValueError(f"未找到质量闸门: {gate_name}")
        
        gate = self.quality_gates[gate_name]
        return await gate.evaluate(content, self)
    
    async def execute_full_pipeline(self, inputs: Dict[str, Any]) -> AgentResult:
        """执行完整的流水线"""
        pipeline_data = inputs.copy()
        
        for step in self.pipeline_steps:
            self.current_stage = step.stage
            result = await self.execute_pipeline_step(step, pipeline_data)
            
            if not result.success:
                self.current_stage = None
                return result
            
            # 将结果添加到流水线数据中
            for output in step.outputs:
                if output in ["blueprint", "arc_outline", "chapter_summary", "chapter_content", 
                             "validation_results", "improved_content", "updated_memory", "evaluation_results"]:
                    pipeline_data[output] = result.content
        
        self.current_stage = None
        return AgentResult(
            success=True,
            content=pipeline_data,
            feedback="完整流水线执行成功"
        )
    
    async def generate_chapter_with_quality_loop(self, inputs: Dict[str, Any], max_iterations: int = 3) -> AgentResult:
        """生成章节的完整质量闭环"""
        current_iteration = 0
        
        while current_iteration < max_iterations:
            logger.info(f"开始第 {current_iteration + 1} 次质量闭环")
            
            # 执行完整的流水线
            pipeline_result = await self.execute_full_pipeline(inputs)
            
            if pipeline_result.success:
                validation_results = pipeline_result.content.get("validation_results", {})
                
                # 检查是否通过所有质量闸门
                if isinstance(validation_results, dict) and validation_results.get("overall_passed", False):
                    logger.info("章节生成成功通过所有质量闸门")
                    return pipeline_result
                else:
                    logger.info("质量闸门未通过，开始改进")
                    # 为下一次迭代准备反馈
                    if isinstance(validation_results, dict):
                        feedback = []
                        gate_results = validation_results.get("gate_results", {})
                        for gate_name, gate_result in gate_results.items():
                            if not gate_result.get("passed", False):
                                feedback.append(f"{gate_name}: {gate_result.get('feedback', '质量不达标')}")
                        inputs["feedback"] = feedback
                    
                    current_iteration += 1
            else:
                logger.error(f"流水线执行失败: {pipeline_result.feedback}")
                return pipeline_result
        
        # 达到最大迭代次数
        logger.warning("达到最大迭代次数，返回最后一次结果")
        return pipeline_result
    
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
            "registered_agents": [
                "blueprint_agent", "arc_agent", "summary_agent", "content_agent",
                "world_state_agent", "character_agent", "timeline_agent", "foreshadow_agent", "voice_agent",
                "reader_engagement_agent", "style_monitor_agent", "simulated_reader_agent", "analysis_agent",
                "improve_agent", "config_architect", "config_updater"
            ],
            "quality_gates": list(self.quality_gates.keys()),
            "pipeline_steps": [step.stage.value for step in self.pipeline_steps]
        }
    
    # ==================== 新的流水线接口方法 ====================
    
    async def create_chapter_with_pipeline(self, chapter: Chapter, novel: Novel, 
                                         language: str = "Chinese", 
                                         word_count_min: int = 1000, 
                                         word_count_max: int = 3000) -> Dict:
        """
        使用流水线模式创建章节
        
        Args:
            chapter: 章节对象
            novel: 小说对象
            language: 语言
            word_count_min: 最小字数
            word_count_max: 最大字数
            
        Returns:
            创建结果
        """
        logger.info(f"使用流水线模式创建章节: {chapter.title}")
        
        try:
            # 准备输入数据
            inputs = {
                "concept": novel.concept or "继续故事发展",
                "config": {
                    "language": language,
                    "word_count_min": word_count_min,
                    "word_count_max": word_count_max
                },
                "memory_context": self.memory_manager.get_context_for_chapter_creation(),
                "language": language,
                "word_count_min": word_count_min,
                "word_count_max": word_count_max,
                "existing_title": chapter.title
            }
            
            # 如果已有弧线大纲，跳过前面的步骤
            if self.memory_manager.current_arc_outline:
                inputs["arc_outline"] = self.memory_manager.current_arc_outline
            
            # 执行质量闭环
            result = await self.generate_chapter_with_quality_loop(inputs)
            
            if result.success:
                # 更新章节对象
                content_data = result.content
                
                if "chapter_content" in content_data:
                    chapter_content = content_data["chapter_content"]
                    
                    # 解析章节内容
                    from ...utils.json_utils import safe_extract_json_with_fallback
                    
                    if isinstance(chapter_content, str) and chapter_content.startswith('{'):
                        fallback_data = {"content": chapter_content}
                        parsed_content = safe_extract_json_with_fallback(chapter_content, fallback_data)
                        chapter.content = parsed_content.get('content', chapter_content)
                        if 'title' in parsed_content and not chapter.title:
                            chapter.title = parsed_content['title']
                    else:
                        chapter.content = chapter_content
                
                if "chapter_summary" in content_data:
                    chapter.summary = content_data["chapter_summary"]
                
                # 更新记忆管理器
                self.memory_manager.add_chapter_summary(
                    chapter.id, 
                    chapter.title, 
                    chapter.summary
                )
                
                return {
                    "status": "success",
                    "chapter": {
                        "title": chapter.title,
                        "summary": chapter.summary,
                        "content": chapter.content
                    },
                    "pipeline_result": content_data,
                    "quality_passed": content_data.get("validation_results", {}).get("overall_passed", False)
                }
            else:
                return {
                    "status": "error",
                    "message": result.feedback,
                    "pipeline_result": result.content
                }
                
        except Exception as e:
            logger.error(f"流水线创建章节失败: {e}")
            return {
                "status": "error",
                "message": str(e)
            }
    def _generate_novel_recommendations(self, chapters: List[Dict], overall_quality: float, pass_rate: float) -> List[str]:
        """
        基于章节质量生成小说改进建议
        
        Args:
            chapters: 章节列表
            overall_quality: 整体质量分数
            pass_rate: 质量通过率
            
        Returns:
            改进建议列表
        """
        recommendations = []
        
        # 基于整体质量给出建议
        if overall_quality < 0.6:
            recommendations.append("整体内容质量较低，建议重新审视故事结构和写作风格")
        elif overall_quality < 0.8:
            recommendations.append("内容质量中等，建议加强情节连贯性和角色刻画")
        else:
            recommendations.append("内容质量良好，可以考虑进一步优化细节")
        
        # 基于通过率给出建议
        if pass_rate < 0.5:
            recommendations.append("大部分章节未通过质量检查，建议全面重写")
        elif pass_rate < 0.8:
            recommendations.append("部分章节需要改进，建议重点修改未通过的章节")
        else:
            recommendations.append("大部分章节质量达标，可以进行发布准备")
        
        # 分析具体问题
        failed_chapters = [ch for ch in chapters if not ch.get("quality_passed", False)]
        if failed_chapters:
            recommendations.append(f"有 {len(failed_chapters)} 个章节需要重点关注和改进")
        
        # 分析常见问题
        common_issues = []
        for chapter in chapters:
            pipeline_result = chapter.get("pipeline_result", {})
            validation_results = pipeline_result.get("validation_results", {})
            if isinstance(validation_results, dict):
                gate_results = validation_results.get("gate_results", {})
                for gate_name, gate_result in gate_results.items():
                    if not gate_result.get("passed", False):
                        common_issues.append(gate_name)
        
        # 统计最常见的问题
        from collections import Counter
        issue_counts = Counter(common_issues)
        for issue, count in issue_counts.most_common(3):
            if count > 1:
                recommendations.append(f"多个章节在 {issue} 方面存在问题，建议统一改进")
        
        return recommendations