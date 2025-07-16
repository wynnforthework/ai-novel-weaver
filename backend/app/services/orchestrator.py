"""
协调器服务：负责协调各个agent的工作
"""
import json
from typing import Dict, Any, List, Optional, cast
from sqlalchemy.orm import Session
from ..db.models.novel import Novel as NovelORM, Arc as ArcORM, Chapter as ChapterORM
from ..schemas.novel import ChapterCreateConfig
from ..services.llm_service import LLMService
from ..services.context_assembler import ContextAssembler
from ..core.agents.content import ContentAgent
from ..core.memory.episodic import EpisodicLayer
from ..core.memory.semantic import SemanticLayer
from ..core.config_manager import get_config_manager
from ..utils.json_utils import safe_extract_json_with_fallback
import logging

logger = logging.getLogger(__name__)

# 获取配置管理器
_config_manager = get_config_manager()

class Orchestrator:
    """协调器类，负责协调各个agent的工作"""
    
    def __init__(self, db: Session, novel: NovelORM, llm_service: LLMService):
        self.db = db
        self.novel = novel
        self.llm_service = llm_service
        self.context_assembler = ContextAssembler(db, novel)
        self.content_agent = ContentAgent(llm_service)
        self.episodic_layer = EpisodicLayer(db)
        self.semantic_layer = SemanticLayer(db)
    
    def generate_chapter_for_arc(self, arc: ArcORM, config: Optional[ChapterCreateConfig] = None) -> ChapterORM:
        """为指定的arc生成章节"""
        logger.info(f"开始为arc '{arc.title}' 生成章节")
        
        # 1. 组装上下文
        context_query = f"What is the immediate context for starting a new chapter in the arc '{arc.title}'?"
        context = self.context_assembler.assemble(context_query)
        
        # 2. 确定配置
        novel_config = cast(dict, self.novel.config) or {}
        
        if config:
            # 合并配置
            final_config = {
                "word_count_min": config.word_count_min or novel_config.get("word_count_min", _config_manager.get_chapter_word_count_min()),
                "language": config.language or novel_config.get("language", _config_manager.get_language()),
                "summary": config.summary,
                "existing_title": config.existing_title,
            }
        else:
            final_config = {
                "word_count_min": novel_config.get("word_count_min", _config_manager.get_chapter_word_count_min()),
                "language": novel_config.get("language", _config_manager.get_language()),
                "summary": "Continue the story logically from the previous chapter.",
                "existing_title": None,
            }
        
        logger.info(f"使用配置: {final_config}")
        
        # 3. 生成章节
        raw_response = self.content_agent.execute(
            summary=final_config.get("summary", "Continue the story logically."),
            context=context,
            language=final_config.get("language", _config_manager.get_language()),
            word_count_min=final_config.get("word_count_min", _config_manager.get_chapter_word_count_min()),
            existing_title=final_config.get("existing_title")
        )
        
        # 4. 解析响应
        fallback_data = {
            'title': f"第{len(arc.chapters) + 1}章",
            'summary': final_config.get("summary", "AI生成章节时遇到了问题。"),
            'content': "AI生成章节内容时遇到了问题，但故事仍将继续。"
        }
        
        generated_data = safe_extract_json_with_fallback(raw_response, fallback_data)
        
        # 5. 创建章节
        chapter = ChapterORM(
            title=generated_data.get('title', fallback_data['title']),
            summary=generated_data.get('summary', fallback_data['summary']),
            content=generated_data.get('content', fallback_data['content']),
            order=self._get_next_chapter_order(arc),
            arc_id=arc.id
        )
        
        # 6. 保存到数据库
        self.db.add(chapter)
        self.db.commit()
        self.db.refresh(chapter)
        
        # 7. 更新记忆层
        self.episodic_layer.add_chapter_memory(chapter)
        self.semantic_layer.add_chapter_context(chapter)
        
        logger.info(f"章节生成成功: {chapter.title}")
        return chapter
    
    def generate_new_chapter_for_arc(self, arc: ArcORM, config_override: Optional[ChapterCreateConfig] = None) -> ChapterORM | None:
        """
        为指定的arc生成新章节，应用可选的配置覆盖
        """
        logger.info(f"开始为Arc '{arc.title}' 生成新章节")
        
        # 1. 组装上下文
        context_query = f"What is the immediate context for starting a new chapter in the arc '{arc.title}'?"
        context = self.context_assembler.assemble(context_query)
        
        # 2. 确定配置
        novel_config = cast(dict, self.novel.config) or {}
        if config_override:
            # 合并覆盖配置与小说基础配置
            final_config = {
                "word_count_min": config_override.word_count_min or novel_config.get("word_count_min", _config_manager.get_chapter_word_count_min()),
                "language": config_override.language or novel_config.get("language", _config_manager.get_language()),
                "summary": config_override.summary,
                "existing_title": config_override.existing_title,
            }
        else:
            final_config = {
                "word_count_min": novel_config.get("word_count_min", _config_manager.get_chapter_word_count_min()),
                "language": novel_config.get("language", _config_manager.get_language()),
                "summary": "Continue the story logically from the previous chapter.",
                "existing_title": None,
            }
            
        logger.info(f"使用最终配置: {final_config}")
        
        # 3. 生成章节内容
        raw_response = self.content_agent.execute(
            summary=final_config.get("summary", "Continue the story logically."),
            context=context,
            language=final_config.get("language", _config_manager.get_language()),
            word_count_min=final_config.get("word_count_min", _config_manager.get_chapter_word_count_min()),
            existing_title=final_config.get("existing_title")
        )
        
        # 4. 解析响应并创建章节
        try:
            fallback_data = {
                'title': f"第{len(arc.chapters) + 1}章",
                'summary': final_config.get("summary", "AI生成章节时遇到了问题。"),
                'content': "AI生成章节内容时遇到了问题，但故事仍将继续。"
            }
            
            generated_data = safe_extract_json_with_fallback(raw_response, fallback_data)
            
            new_chapter = ChapterORM(
                title=generated_data.get('title', fallback_data['title']),
                summary=generated_data.get('summary', fallback_data['summary']),
                content=generated_data.get('content', fallback_data['content']),
                order=self._get_next_chapter_order(arc),
                arc_id=arc.id
            )
            
            # 添加到arc的chapters列表
            arc.chapters.append(new_chapter)
            
            # 提交数据库更改
            self.db.commit()
            self.db.refresh(new_chapter)
            
            logger.info(f"新章节生成成功: {new_chapter.title}")
            return new_chapter
            
        except Exception as e:
            logger.error(f"生成新章节失败: {str(e)}")
            self.db.rollback()
            return None
    
    def _get_next_chapter_order(self, arc: ArcORM) -> int:
        """获取下一个章节序号"""
        if not arc.chapters:
            return 1
        return max(chapter.order for chapter in arc.chapters) + 1 