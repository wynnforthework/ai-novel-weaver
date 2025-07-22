from typing import Dict, List, Any, Optional, Tuple, Callable
import logging
import json
import asyncio
from enum import Enum
from dataclasses import dataclass
from datetime import datetime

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
from sqlalchemy.orm import Session
from ...models.novel import Novel as NovelORM, Volume as VolumeORM, Arc as ArcORM, Chapter as ChapterORM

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
                    elif validator_name == "world_consistency_validator":
                        # WorldConsistencyValidator需要chapter对象和world_state
                        mock_chapter = type('obj', (object,), {
                            'content': content,
                            'title': '验证章节',
                            'summary': ''
                        })
                        world_state = coordinator.memory_manager.world_state
                        result = validator.execute(mock_chapter, world_state)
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
        logger.info(f"🚀 开始初始化小说，概念: {concept}")
        logger.info(f"📋 初始配置: {initial_config.get('novel_config', {}).get('basic_settings', {}).get('title', '未命名')}")
        
        try:
            # 步骤1: 使用ConfigArchitectAgent创建基础配置
            logger.info("⚙️ 步骤1: 使用ConfigArchitectAgent创建基础配置...")
            config_response = self.config_architect.execute(
                f"创建一本基于以下概念的小说配置：{concept}",
                initial_config,
                novel_id=self.novel_id,
                db=db
            )
            logger.info(f"✅ 配置创建成功: {config_response.get('novel_config', {}).get('basic_settings', {}).get('title', '未命名')}")

            # 步骤2: 使用StoryBlueprintAgent生成故事蓝图（基于配置）
            logger.info("📝 步骤2: 使用StoryBlueprintAgent生成故事蓝图...")

            # 将novel_config传递给蓝图生成，确保数据连贯性
            novel_config = config_response.get('novel_config', {})
            logger.info(f"传递给蓝图的配置包含: world_building={bool(novel_config.get('world_building'))}, characters={bool(novel_config.get('characters'))}")

            blueprint = self.blueprint_agent.execute(
                concept,
                novel_config=novel_config,
                novel_id=self.novel_id,
                db=db
            )
            logger.info(f"✅ 故事蓝图生成成功（基于配置）: {blueprint[:100]}...")
            
            # 步骤3: 将故事蓝图保存到记忆管理器
            logger.info("💾 步骤3: 保存故事蓝图到记忆管理器...")
            try:
                # 直接传递蓝图字符串，让MemoryManager处理解析
                self.memory_manager.set_story_blueprint(blueprint)
                logger.info("✅ 故事蓝图已保存到记忆管理器")
            except Exception as e:
                logger.error(f"❌ 保存蓝图失败: {e}")
                # 如果保存失败，尝试保存为原始文本
                self.memory_manager.set_story_blueprint({"raw_blueprint": blueprint})
                logger.info("✅ 原始蓝图已保存到记忆管理器")
            
            # 步骤4: 保存记忆状态
            if db:
                logger.info("💾 步骤4: 保存记忆状态到数据库...")
                self.memory_manager.save_to_db(db)
                logger.info("✅ 记忆状态已保存到数据库")
            
            logger.info("🎉 小说初始化完成")
            return {
                "status": "success",
                "message": "Novel initialized successfully",
                "blueprint": blueprint,
                "config": config_response
            }
        except Exception as e:
            logger.error(f"❌ 小说初始化失败: {e}", exc_info=True)
            return {
                "status": "error",
                "message": str(e)
            }
    
    def plan_next_step(self, novel: NovelORM) -> str:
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
    
    def create_arc_outline(self, volume: VolumeORM) -> str:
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
        arc_outline = self.arc_agent.execute(
            context["volume_blueprint"],
            json.dumps(context),
            novel_id=self.novel_id,
            db=None  # 这里需要传递db，但当前方法没有db参数
        )
        
        # 将情节弧线大纲保存到记忆管理器
        self.memory_manager.set_arc_outline(arc_outline)
        
        return arc_outline

    def analyze_chapter(self, chapter: ChapterORM, db=None) -> Dict:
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
        character_updates = self.character_agent.execute(chapter, existing_characters, novel_id=self.novel_id, db=db)
        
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
    async def auto_create_novel_section(self, db: Session, novel_id: int, concept: str, chapter_count: int = 3) -> Dict[str, Any]:
        """
        自动创建小说的一个部分，包括情节弧线和多个章节
        """
        novel = db.query(NovelORM).filter(NovelORM.id == novel_id).first()
        if not novel:
            raise ValueError(f"Novel with id {novel_id} not found.")
        
        # 步骤1: 规划下一步行动
        decision = self.plan_next_step(novel)
        
        results = {
            "decision": decision,
            "volumes": [],
            "arcs": [],
            "chapters": []
        }
        
        # 步骤2: 根据决策执行相应操作
        # 如果小说没有任何卷，总是创建第一个卷
        if not novel.volumes:
            logger.info("小说没有任何卷，创建第一个卷")
            # 创建新卷
            volume_title = f"第 1 卷"
            new_volume = VolumeORM(title=volume_title, novel_id=novel.id)
            novel.volumes.append(new_volume)
            db.commit()
            db.refresh(new_volume)
            results["volumes"].append(new_volume)
            
            # 创建情节弧线ORM对象（让流水线处理弧线大纲）
            new_arc = ArcORM(
                title=f"第 1 情节弧线",
                summary="",  # 流水线会填充这个
                volume_id=new_volume.id
            )
            new_volume.arcs.append(new_arc)
            db.commit()
            db.refresh(new_arc)
            results["arcs"].append(new_arc)
            
            # 为新情节弧线创建章节，从第1章开始
            for i in range(chapter_count):
                chapter = await self._create_chapter_with_pipeline_helper(db, new_arc, novel, chapter_number=i+1)
                results["chapters"].append(chapter)
        
        elif decision == "GENERATE_NEW_VOLUME" and novel.volumes:
            # 创建新卷
            volume_title = f"第 {len(novel.volumes) + 1} 卷"
            new_volume = VolumeORM(title=volume_title, novel_id=novel.id)
            novel.volumes.append(new_volume)
            db.commit()
            db.refresh(new_volume)
            results["volumes"].append(new_volume)
            
            # 创建情节弧线ORM对象（让流水线处理弧线大纲）
            new_arc = ArcORM(
                title=f"第 {len(new_volume.arcs) + 1} 情节弧线",
                summary="",  # 流水线会填充这个
                volume_id=new_volume.id
            )
            new_volume.arcs.append(new_arc)
            db.commit()
            db.refresh(new_arc)
            results["arcs"].append(new_arc)
            
            # 为新情节弧线创建章节，从第1章开始
            for i in range(chapter_count):
                chapter = await self._create_chapter_with_pipeline_helper(db, new_arc, novel, chapter_number=i+1)
                results["chapters"].append(chapter)
        
        elif decision == "GENERATE_NEW_ARC":
            # 获取最新卷
            current_volume = novel.volumes[-1] if novel.volumes else None
            if not current_volume:
                raise ValueError("No volumes found in novel.")
            
            # 创建情节弧线ORM对象（让流水线处理弧线大纲）
            new_arc = ArcORM(
                title=f"第 {len(current_volume.arcs) + 1} 情节弧线",
                summary="",  # 流水线会填充这个
                volume_id=current_volume.id
            )
            current_volume.arcs.append(new_arc)
            db.commit()
            db.refresh(new_arc)
            results["arcs"].append(new_arc)
            
            # 为新情节弧线创建章节，从第1章开始
            for i in range(chapter_count):
                chapter = await self._create_chapter_with_pipeline_helper(db, new_arc, novel, chapter_number=i+1)
                results["chapters"].append(chapter)
        
        else:  # GENERATE_CHAPTER
            # 获取最新情节弧线
            current_volume = novel.volumes[-1] if novel.volumes else None
            if not current_volume:
                raise ValueError("No volumes found in novel.")
            
            current_arc = current_volume.arcs[-1] if current_volume.arcs else None
            if not current_arc:
                raise ValueError("No arcs found in current volume.")
            
            # 计算全局章节编号：获取小说中所有章节的总数
            total_chapters = sum(len(arc.chapters) for volume in novel.volumes for arc in volume.arcs)
            
            # 为当前情节弧线创建新章节，从全局下一章开始
            for i in range(chapter_count):
                chapter = await self._create_chapter_with_pipeline_helper(db, current_arc, novel, chapter_number=total_chapters + i + 1)
                results["chapters"].append(chapter)
        
        return results

    async def _create_chapter_with_pipeline_helper(self,db: Session, arc: ArcORM, novel: NovelORM, chapter_number: int = None) -> ChapterORM:
        """辅助函数：使用流水线模式创建章节"""
        novel_config = novel.config or {}
        
        # 确定章节编号
        if chapter_number is None:
            chapter_number = len(arc.chapters) + 1
        
        # 创建临时章节对象 - 标题只保存内容部分，不包含"第x章"前缀
        temp_chapter = ChapterORM(
            title="",  # 初始为空，由流水线生成内容标题
            summary="",
            content="",
            arc_id=arc.id
        )
        arc.chapters.append(temp_chapter)
        db.commit()
        db.refresh(temp_chapter)
        
        # 使用流水线模式创建章节
        pipeline_result = await self.create_chapter_with_pipeline(
            temp_chapter,   # 章节对象
            novel,
            language=novel_config.get("language", "Chinese"),
            word_count_min=novel_config.get("word_count_min", 1000),
            word_count_max=novel_config.get("word_count_max", 3000),
            chapter_number=chapter_number  # 传递章节编号
        )
        
        if pipeline_result.get("status") == "success":
            chapter_data = pipeline_result.get("chapter", {})
            temp_chapter.title = chapter_data.get("title", temp_chapter.title)
            temp_chapter.summary = chapter_data.get("summary", temp_chapter.summary)
            temp_chapter.content = chapter_data.get("content", temp_chapter.content)
            
            # 如果流水线产生了弧线大纲，更新弧线对象
            pipeline_data = pipeline_result.get("pipeline_result", {})
            if "arc_outline" in pipeline_data and not arc.summary:
                arc.summary = pipeline_data["arc_outline"]
                logger.info(f"更新弧线大纲: {arc.title}")
            
            db.commit()
            db.refresh(temp_chapter)
        
        return temp_chapter

    def analyze_novel_quality(self, novel: NovelORM) -> Dict:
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
    
    def improve_chapter(self, chapter: ChapterORM, feedback: List[str], language: str, word_count_min: int, word_count_max: int) -> str:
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
            # 导入错误检查工具
            from ...utils.llm_error_handler import check_llm_response_for_errors, is_fatal_error
            if step.stage == PipelineStage.BLUEPRINT:
                # 检查是否已经有故事蓝图
                if self.memory_manager.blueprint and self.memory_manager.blueprint.get("full_blueprint"):
                    logger.info("跳过故事蓝图生成，使用已有的蓝图")
                    result = self.memory_manager.blueprint["full_blueprint"]
                else:
                    result = agent.execute(inputs.get("concept", ""))
            elif step.stage == PipelineStage.ARC_OUTLINE:
                # 检查是否已经有弧线大纲
                if self.memory_manager.current_arc_outline:
                    logger.info("跳过弧线大纲生成，使用已有的弧线大纲")
                    result = self.memory_manager.current_arc_outline
                else:
                    result = agent.execute(inputs.get("blueprint", ""), json.dumps(inputs.get("memory_context", {})))
            elif step.stage == PipelineStage.CHAPTER_SUMMARY:
                # SummaryAgent只接受2个参数：arc_outline和context
                arc_outline = inputs.get("arc_outline", "")
                memory_context = json.dumps(inputs.get("memory_context", {}))
                
                # 如果有章节编号，将其添加到弧线大纲中
                chapter_number = inputs.get("chapter_number")
                if chapter_number:
                    arc_outline = f"### 当前章节：第{chapter_number}章\n\n{arc_outline}"
                
                result = agent.execute(arc_outline, memory_context)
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

            # 检查结果是否包含LLM错误
            if isinstance(result, str) and check_llm_response_for_errors(result, raise_on_fatal=False):
                if is_fatal_error(result):
                    # 致命错误，立即终止流程
                    logger.error(f"检测到致命LLM错误，终止流程: {result}")
                    return AgentResult(
                        success=False,
                        content=None,
                        feedback=f"LLM服务致命错误: {result}"
                    )
                else:
                    # 非致命错误，记录但继续
                    logger.warning(f"检测到LLM错误，但继续执行: {result}")

            # 记录执行历史（在保存执行数据之前）
            execution_record = {
                "stage": step.stage.value,
                "agent": step.agent_name,
                "success": True,
                "executed_at": datetime.now().isoformat(),
                "feedback": "执行成功"
            }
            self.execution_history.append(execution_record)

            # 保存执行数据到流水线监控系统
            self._save_pipeline_execution_data(step, result, inputs)

            logger.info(f"步骤完成: {step.stage.value} - {step.agent_name}, 总进度: {len(self.execution_history)}/{len(self.pipeline_steps)}")
            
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
                        'title': inputs.get('existing_title', '未命名章节'),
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
            # 检查是否已经跳过某些步骤
            if step.stage == PipelineStage.BLUEPRINT and "blueprint" in pipeline_data:
                logger.info("跳过故事蓝图生成，使用已有的蓝图")
                continue
            elif step.stage == PipelineStage.ARC_OUTLINE and "arc_outline" in pipeline_data:
                logger.info("跳过弧线大纲生成，使用已有的大纲")
                continue
            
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

        # 记录详细的进度信息
        logger.info(f"流水线状态: 已完成 {completed_stages}/{total_stages} 步骤, 进度: {progress:.2%}")
        logger.info(f"已完成阶段: {completed_stage_names}")
        logger.info(f"剩余阶段: {remaining_stages}")
        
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
    
    async def create_chapter_with_pipeline(self, chapter: ChapterORM, novel: NovelORM, 
                                         language: str = "Chinese", 
                                         word_count_min: int = 1000, 
                                         word_count_max: int = 3000,
                                         chapter_number: int = None) -> Dict:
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
                "concept": novel.high_level_concept or "继续故事发展",
                "config": {
                    "language": language,
                    "word_count_min": word_count_min,
                    "word_count_max": word_count_max
                },
                "memory_context": self.memory_manager.get_context_for_chapter_creation(),
                "language": language,
                "word_count_min": word_count_min,
                "word_count_max": word_count_max,
                "existing_title": chapter.title,
                "chapter_number": chapter_number  # 使用传递的章节编号
            }
            
            # 如果已有弧线大纲，添加到输入中
            if self.memory_manager.current_arc_outline:
                inputs["arc_outline"] = self.memory_manager.current_arc_outline
                logger.info("使用已有的弧线大纲")
            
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
                        # 处理标题：只保存内容部分，去除"第x章"前缀
                        if 'title' in parsed_content:
                            title = parsed_content['title']
                            # 去除"第x章"前缀，只保留内容部分
                            if title.startswith('第') and '章' in title:
                                # 找到"章"的位置，取后面的内容
                                chapter_index = title.find('章')
                                if chapter_index != -1:
                                    content_title = title[chapter_index + 1:].strip()
                                    # 如果内容为空或只有标点符号，使用默认标题
                                    if not content_title or content_title in ['：', ':', '、', '，', ',']:
                                        content_title = "未命名章节"
                                    chapter.title = content_title
                                else:
                                    chapter.title = title
                            else:
                                chapter.title = title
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
    
    def _save_pipeline_execution_data(self, step: PipelineStep, result: Any, inputs: Dict[str, Any]):
        """保存流水线执行数据到监控系统（直接保存到全局存储）"""
        try:
            # 同时保存到数据库的agent_sessions表
            self._save_to_agent_sessions(step, result, inputs)
            # 将AgentResult对象转换为可序列化的字典
            serializable_result = self._make_serializable(result)
            serializable_inputs = self._make_serializable(inputs)

            # 准备执行数据
            execution_key = f"{step.stage.value}_{step.agent_name}"
            execution_data = {
                "stage": step.stage.value,
                "agent": step.agent_name,
                "inputs": serializable_inputs,
                "result": serializable_result,
                "executed_at": datetime.now().isoformat(),
                "success": True
            }

            # 直接保存到全局存储（避免HTTP请求）
            from ...api.v1.pipeline import pipeline_execution_data

            if self.novel_id not in pipeline_execution_data:
                pipeline_execution_data[self.novel_id] = {}

            pipeline_execution_data[self.novel_id][execution_key] = execution_data

            logger.info(f"成功保存流水线执行数据: {execution_key}")

        except Exception as e:
            logger.warning(f"保存流水线执行数据失败: {str(e)}")
            # 不抛出异常，避免影响主流程

    def _save_to_agent_sessions(self, step: PipelineStep, result: Any, inputs: Dict[str, Any]):
        """保存智能体执行数据到数据库"""
        try:
            from ...services.agent_data_service import AgentDataService
            from ...db.session import SessionLocal

            # 创建数据库会话
            db = SessionLocal()
            try:
                agent_data_service = AgentDataService(db)

                # 序列化输入数据
                serializable_inputs = self._make_serializable(inputs)

                # 创建会话记录
                session = agent_data_service.create_agent_session(
                    novel_id=self.novel_id,
                    session_type="chapter_creation",
                    agent_type=step.agent_name or step.stage.value.lower(),
                    input_data=serializable_inputs
                )

                # 序列化输出数据
                serializable_result = self._make_serializable(result)

                # 立即完成会话记录
                agent_data_service.complete_agent_session(
                    session_id=session.id,
                    output_data={"result": serializable_result} if result else None,
                    execution_time=1000,  # 默认执行时间
                    error_message=None
                )

                logger.info(f"成功保存智能体会话: {step.agent_name} for novel {self.novel_id}")

            finally:
                db.close()

        except Exception as e:
            logger.warning(f"保存智能体会话失败: {str(e)}")
            # 不抛出异常，避免影响主流程

    def _make_serializable(self, obj: Any) -> Any:
        """将对象转换为可JSON序列化的格式"""
        if obj is None:
            return None

        # 处理AgentResult对象
        if hasattr(obj, '__dataclass_fields__'):  # 检查是否是dataclass
            if hasattr(obj, 'success'):  # AgentResult对象
                return {
                    'success': getattr(obj, 'success', False),
                    'content': self._make_serializable(getattr(obj, 'content', None)),
                    'feedback': getattr(obj, 'feedback', ''),
                    'score': getattr(obj, 'score', None),
                    'metadata': self._make_serializable(getattr(obj, 'metadata', {})),
                    'validation_result': self._make_serializable(getattr(obj, 'validation_result', None))
                }
            else:
                # 其他dataclass对象，转换为字典
                return {field: self._make_serializable(getattr(obj, field, None))
                       for field in obj.__dataclass_fields__}

        # 处理字典
        if isinstance(obj, dict):
            return {key: self._make_serializable(value) for key, value in obj.items()}

        # 处理列表和元组
        if isinstance(obj, (list, tuple)):
            return [self._make_serializable(item) for item in obj]

        # 处理基本类型
        if isinstance(obj, (str, int, float, bool)):
            return obj

        # 处理日期时间对象
        if hasattr(obj, 'isoformat'):
            return obj.isoformat()

        # 处理其他对象，尝试转换为字符串
        try:
            import json
            json.dumps(obj)  # 测试是否可序列化
            return obj
        except (TypeError, ValueError):
            # 如果无法序列化，转换为字符串表示
            return str(obj)