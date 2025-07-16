"""
章节服务：负责创建、更新和管理章节内容
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from ..db.models.novel import Chapter, Arc
from ..schemas.novel import ChapterCreateConfig, ChapterUpdateConfig, ChapterRegenerateConfig, ChapterBulkCreateConfig
from ..core.agents.content import ContentAgent
from ..core.agents.improve import ImproveAgent
from ..services.llm_service import LLMService
from ..core.config_manager import _config_manager
from ..crud import chapter as chapter_crud
from ..crud.arc import get_arc
from ..crud.chapter import get_chapter, create_chapter
import logging

logger = logging.getLogger(__name__)

class ChapterService:
    """章节服务类"""
    
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service
        self.content_agent = ContentAgent(llm_service)
        self.improve_agent = ImproveAgent(llm_service)
    
    def create_chapter(self, db: Session, arc: Arc, config: ChapterCreateConfig) -> Chapter:
        """创建新章节"""
        try:
            # 获取小说配置
            novel_config = arc.volume.novel.config or {}
            
            # 创建章节
            chapter = Chapter(
                title=config.existing_title or "第一章",
                summary=config.summary,
                content="",
                order=self._get_next_chapter_order(arc),
                arc_id=arc.id
            )
            
            # 构建上下文
            context = self._build_context_for_chapter(arc)
            
            # 生成章节内容
            content = self.content_agent.execute(
                summary=config.summary,
                context=context,
                language=config.language or novel_config.get("language", _config_manager.get_language()),
                word_count_min=config.word_count_min or novel_config.get("word_count_min", _config_manager.get_chapter_word_count_min()),
                existing_title=config.existing_title
            )
            
            chapter.content = content
            
            # 设置章节标题
            if not config.existing_title:
                chapter.title = f"第{chapter.order}章"
            
            db.add(chapter)
            db.commit()
            db.refresh(chapter)
            
            logger.info(f"创建章节成功: {chapter.title}")
            return chapter
            
        except Exception as e:
            db.rollback()
            logger.error(f"创建章节失败: {str(e)}")
            raise
    
    def update_chapter(self, db: Session, chapter: Chapter, config: ChapterUpdateConfig) -> Chapter:
        """更新章节内容"""
        try:
            # 获取小说配置
            novel_config = chapter.arc.volume.novel.config or {}
            
            # 更新标题和摘要
            if config.existing_title:
                chapter.title = config.existing_title
            if config.summary:
                chapter.summary = config.summary
            
            # 重新生成内容
            if config.summary:
                # 构建上下文
                context = self._build_context_for_chapter(chapter.arc)
                
                content = self.content_agent.execute(
                    summary=config.summary,
                    context=context,
                    language=config.language or novel_config.get("language", _config_manager.get_language()),
                    word_count_min=config.word_count_min or novel_config.get("word_count_min", _config_manager.get_chapter_word_count_min()),
                    existing_title=chapter.title
                )
                chapter.content = content
            
            db.commit()
            db.refresh(chapter)
            
            logger.info(f"更新章节成功: {chapter.title}")
            return chapter
            
        except Exception as e:
            db.rollback()
            logger.error(f"更新章节失败: {str(e)}")
            raise
    
    def regenerate_chapter(self, db: Session, chapter: Chapter, config: ChapterCreateConfig) -> Chapter:
        """重新生成章节内容"""
        try:
            # 获取小说配置
            novel_config = chapter.arc.volume.novel.config or {}
            
            # 构建上下文
            context = self._build_context_for_chapter(chapter.arc)
            
            # 重新生成内容
            content = self.content_agent.execute(
                summary=config.summary,
                context=context,
                language=config.language or novel_config.get("language", _config_manager.get_language()),
                word_count_min=config.word_count_min or novel_config.get("word_count_min", _config_manager.get_chapter_word_count_min()),
                existing_title=chapter.title
            )
            
            chapter.content = content
            
            db.commit()
            db.refresh(chapter)
            
            logger.info(f"重新生成章节成功: {chapter.title}")
            return chapter
            
        except Exception as e:
            db.rollback()
            logger.error(f"重新生成章节失败: {str(e)}")
            raise
    
    def improve_chapter(self, db: Session, chapter: Chapter, feedback: list, config: Optional[ChapterUpdateConfig] = None) -> Chapter:
        """改进章节内容"""
        try:
            # 获取小说配置
            novel_config = chapter.arc.volume.novel.config or {}
            
            # 使用改进Agent
            word_count_min = _config_manager.get_chapter_word_count_min()
            if config and config.word_count_min:
                word_count_min = config.word_count_min
            elif novel_config.get("word_count_min"):
                word_count_min = novel_config["word_count_min"]
            
            improved_content = self.improve_agent.execute(
                original_content=chapter.content,
                summary=chapter.summary,
                feedback=feedback,
                language=novel_config.get("language", _config_manager.get_language()),
                word_count_min=word_count_min,
            )
            
            chapter.content = improved_content
            
            db.commit()
            db.refresh(chapter)
            
            logger.info(f"改进章节成功: {chapter.title}")
            return chapter
            
        except Exception as e:
            db.rollback()
            logger.error(f"改进章节失败: {str(e)}")
            raise
    
    def _get_next_chapter_order(self, arc: Arc) -> int:
        """获取下一个章节序号"""
        if not arc.chapters:
            return 1
        return max(chapter.order for chapter in arc.chapters) + 1
    
    def _get_previous_chapter_content(self, arc: Arc, current_order: int) -> str:
        """获取前一章节内容"""
        if current_order <= 1:
            return ""
        
        previous_chapters = [
            chapter for chapter in arc.chapters 
            if chapter.order < current_order
        ]
        
        if not previous_chapters:
            return ""
        
        # 返回最近的一章内容
        latest_chapter = max(previous_chapters, key=lambda c: c.order)
        return latest_chapter.content or ""
    
    def _build_context_for_chapter(self, arc: Arc) -> str:
        """为章节构建上下文信息"""
        try:
            context_parts = []
            
            # 添加小说基本信息
            novel = arc.volume.novel
            context_parts.append(f"小说标题: {novel.title}")
            context_parts.append(f"小说概念: {novel.high_level_concept}")
            
            # 添加卷信息
            context_parts.append(f"卷标题: {arc.volume.title}")
            if arc.volume.blueprint:
                context_parts.append(f"卷蓝图: {arc.volume.blueprint}")
            
            # 添加弧线信息
            context_parts.append(f"弧线标题: {arc.title}")
            if arc.summary:
                context_parts.append(f"弧线摘要: {arc.summary}")
            
            # 添加前面章节的摘要
            if arc.chapters:
                previous_summaries = []
                for prev_chapter in arc.chapters:
                    if prev_chapter.summary:
                        previous_summaries.append(f"第{prev_chapter.order}章: {prev_chapter.summary}")
                
                if previous_summaries:
                    context_parts.append(f"前面章节摘要:\n" + "\n".join(previous_summaries))
            
            return "\n".join(context_parts)
            
        except Exception as e:
            logger.error(f"构建章节上下文失败: {str(e)}")
            return "上下文信息构建失败"
    
    def regenerate_chapter_content(self, db: Session, chapter_id: int, config: ChapterRegenerateConfig) -> Optional[Chapter]:
        """重新生成章节内容 - API兼容方法"""
        try:
            chapter = db.query(Chapter).filter(Chapter.id == chapter_id).first()
            if not chapter:
                return None
            
            # 将ChapterRegenerateConfig转换为ChapterCreateConfig
            create_config = ChapterCreateConfig(
                summary=config.summary or chapter.summary,
                word_count_min=config.word_count_min,
                existing_title=config.existing_title or chapter.title,
                language=config.language
            )
            
            return self.regenerate_chapter(db, chapter, create_config)
            
        except Exception as e:
            logger.error(f"重新生成章节内容失败 (ID: {chapter_id}): {str(e)}")
            raise
    
    def bulk_create_chapters(self, db: Session, arc_id: int, config: ChapterBulkCreateConfig) -> List[Chapter]:
        """批量创建章节"""
        try:
            arc = db.query(Arc).filter(Arc.id == arc_id).first()
            if not arc:
                raise ValueError(f"Arc with id {arc_id} not found")
            
            chapters = []
            for i in range(config.chapter_count):
                chapter_number = i + 1
                
                # 为每个章节创建配置
                chapter_config = ChapterCreateConfig(
                    summary=f"{config.base_summary} - 第{chapter_number}部分",
                    word_count_min=config.word_count_min,
                    existing_title=f"第{len(arc.chapters) + chapter_number}章",
                    language=config.language
                )
                
                chapter = self.create_chapter(db, arc, chapter_config)
                chapters.append(chapter)
                
                logger.info(f"批量创建章节 {chapter_number}/{config.chapter_count}: {chapter.title}")
            
            logger.info(f"批量创建完成，共创建 {len(chapters)} 个章节")
            return chapters
            
        except Exception as e:
            logger.error(f"批量创建章节失败 (Arc ID: {arc_id}): {str(e)}")
            raise

# 创建全局的LLMService和ChapterService实例
_llm_service = LLMService()
_chapter_service = ChapterService(_llm_service)

def create_new_chapter(db: Session, arc_id: int, config: ChapterCreateConfig) -> Optional[Chapter]:
    """创建新章节 - API兼容方法"""
    try:
        arc = get_arc(db, arc_id)
        if not arc:
            return None
        
        return _chapter_service.create_chapter(db, arc, config)
        
    except Exception as e:
        logger.error(f"创建新章节失败 (Arc ID: {arc_id}): {str(e)}")
        raise

def create_chapter_outline(db: Session, arc_id: int, config: ChapterCreateConfig):
    """
    为指定情节段创建章节大纲（只有标题和摘要，没有正文）
    """
    try:
        arc = get_arc(db, arc_id)
        if not arc:
            return None
        
        # 获取小说配置
        novel_config = arc.volume.novel.config or {}
        
        # 使用ContentAgent生成章纲
        outline_response = _chapter_service.content_agent.execute_outline_only(
            summary=config.summary or "继续故事情节",
            context=_build_context_for_chapter(arc),
            language=config.language or novel_config.get("language", _config_manager.get_language()),
            existing_title=config.existing_title
        )
        
        # 解析章纲响应
        import json
        try:
            outline_data = json.loads(outline_response)
            title = outline_data.get('title', config.existing_title or f"第{len(arc.chapters) + 1}章")
            summary = outline_data.get('summary', config.summary or "自动生成的章节摘要")
        except json.JSONDecodeError:
            title = config.existing_title or f"第{len(arc.chapters) + 1}章"
            summary = config.summary or "自动生成的章节摘要"
        
        # 创建章节（只有标题和摘要，没有正文）
        chapter_data = {
            "title": title,
            "summary": summary,
            "content": "",  # 没有正文
            "order": len(arc.chapters) + 1,
            "arc_id": arc_id
        }
        
        new_chapter = create_chapter(db, **chapter_data)
        logger.info(f"创建章纲成功: {new_chapter.title}")
        return new_chapter
        
    except Exception as e:
        logger.error(f"创建章纲失败 (Arc ID: {arc_id}): {str(e)}")
        raise

def create_chapter_content(db: Session, chapter_id: int, config: ChapterCreateConfig):
    """
    为已有章纲的章节生成正文内容。
    """
    try:
        chapter = get_chapter(db, chapter_id)
        if not chapter:
            return None
        
        # 获取小说配置
        novel_config = chapter.arc.volume.novel.config or {}
        
        # 使用ContentAgent生成正文内容
        content_response = _chapter_service.content_agent.execute_content_only(
            summary=config.summary or chapter.summary or "继续故事情节",
            context=_build_context_for_chapter(chapter.arc),
            language=config.language or novel_config.get("language", _config_manager.get_language()),
            word_count_min=config.word_count_min or novel_config.get("word_count_min", _config_manager.get_chapter_word_count_min()),
            title=chapter.title
        )
        
        # 解析内容响应
        import json
        try:
            content_data = json.loads(content_response)
            content = content_data.get('content', f"自动生成的正文内容。摘要：{config.summary or chapter.summary or ''}")
        except json.JSONDecodeError:
            content = f"自动生成的正文内容。摘要：{config.summary or chapter.summary or ''}"
        
        chapter.content = content
        db.commit()
        db.refresh(chapter)
        
        logger.info(f"生成正文成功: {chapter.title}")
        return chapter
        
    except Exception as e:
        logger.error(f"生成正文失败 (Chapter ID: {chapter_id}): {str(e)}")
        raise

def _build_context_for_chapter(arc: Arc) -> str:
    """为章节构建上下文信息"""
    try:
        context_parts = []
        
        # 添加小说基本信息
        novel = arc.volume.novel
        context_parts.append(f"小说标题: {novel.title}")
        context_parts.append(f"小说概念: {novel.high_level_concept}")
        
        # 添加卷信息
        context_parts.append(f"卷标题: {arc.volume.title}")
        if arc.volume.blueprint:
            context_parts.append(f"卷蓝图: {arc.volume.blueprint}")
        
        # 添加弧线信息
        context_parts.append(f"弧线标题: {arc.title}")
        if arc.summary:
            context_parts.append(f"弧线摘要: {arc.summary}")
        
        # 添加前面章节的摘要
        if arc.chapters:
            previous_summaries = []
            for prev_chapter in arc.chapters:
                if prev_chapter.summary:
                    previous_summaries.append(f"第{prev_chapter.order}章: {prev_chapter.summary}")
            
            if previous_summaries:
                context_parts.append(f"前面章节摘要:\n" + "\n".join(previous_summaries))
        
        return "\n".join(context_parts) 
    except Exception as e:
        logger.error(f"构建章节上下文失败: {str(e)}")
        return "上下文信息构建失败"