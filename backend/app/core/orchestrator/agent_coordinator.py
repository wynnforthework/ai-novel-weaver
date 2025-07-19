from typing import Dict, List, Any, Optional, Tuple
import logging
import json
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
from ...services.llm_service import LLMService
from ...services.orchestrator import Orchestrator

logger = logging.getLogger(__name__)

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
        
        # 初始化各个智能体
        self.blueprint_agent = StoryBlueprintAgent(llm_service)
        self.arc_agent = ArcOutlineAgent(llm_service)
        self.summary_agent = SummaryAgent(llm_service)
        self.content_agent = ContentAgent(llm_service)
        self.world_state_agent = WorldStateAgent(llm_service)
        self.character_agent = CharacterAgent(llm_service)
        self.analysis_agent = NovelAnalysisAgent(llm_service)
        self.planning_agent = PlanningEvaluationAgent(llm_service)
        self.improve_agent = GenericImproveAgent(llm_service)
        self.config_architect = ConfigArchitectAgent(llm_service)
        self.config_updater = ConfigUpdaterAgent(llm_service)
    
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
                # chapter_content = self.content_agent.execute(
                #     chapter.summary,
                #     context_str,
                #     language="Chinese",
                #     word_count_min=1000,
                #     word_count_max=10000,
                #     existing_title=chapter.title
                # )
                orchestrator = Orchestrator(novel, self.llm_service)
                chapter = orchestrator.generate_new_chapter()
                if chapter is None:
                    return {
                        "status": "error",
                        "message": "Failed to generate chapter content"
                    }
                
                # 尝试解析内容
                # from ...utils.json_utils import safe_extract_json_with_fallback
                
                # if isinstance(chapter_content, str) and chapter_content.startswith('{'):
                #     fallback_data = {"content": chapter_content}
                #     content_data = safe_extract_json_with_fallback(chapter_content, fallback_data)
                #     chapter.content = content_data.get('content', chapter_content)
                # else:
                #     chapter.content = chapter_content
            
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
    
    def auto_create_novel(self, concept: str, config: Dict, target_chapters: int = 3) -> Dict:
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
        
        for i in range(target_chapters):
            chapter_data = self.create_chapter(mock_arc, language, word_count_min, word_count_max)
            
            # 创建模拟Chapter对象用于分析
            mock_chapter = type('obj', (object,), {
                'id': i + 1,
                'title': chapter_data.get("title", f"第{i+1}章"),
                'content': chapter_data.get("content", ""),
                'summary': chapter_data.get("summary", "")
            })
            
            # 分析章节
            analysis = self.analyze_chapter(mock_chapter)
            
            chapters.append({
                "chapter_data": chapter_data,
                "analysis": analysis
            })
        
        # 步骤4: 分析整体质量
        # 注意：在实际实现中，这里应该使用真实的Novel对象
        mock_novel = type('obj', (object,), {
            'id': 1,
            'title': '自动生成的小说',
            'volumes': [mock_volume],
            'language': language
        })
        
        quality_analysis = self.analyze_novel_quality(mock_novel)
        
        return {
            "initialization": init_result,
            "arc_outline": arc_outline,
            "chapters": chapters,
            "quality_analysis": quality_analysis
        }
