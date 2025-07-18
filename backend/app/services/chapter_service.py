import json
import re
import logging
from typing import List, Optional, Dict, Any

from sqlalchemy.orm import Session
from ..schemas.novel import ChapterCreateConfig, ChapterRegenerateConfig, Chapter, ChapterBulkCreateConfig
from ..crud import chapter as chapter_crud, arc as arc_crud
from ..db.models.novel import Novel as NovelORM, Arc as ArcORM, Chapter as ChapterORM
from .llm_service import LLMService
from .context_assembler import ContextAssembler
from ..core.agents.content import ContentAgent
from ..core.memory.episodic import EpisodicLayer
from ..core.memory.semantic import SemanticLayer
from ..core.memory.memory_manager import MemoryManager
from ..core.orchestrator.agent_coordinator import AgentCoordinator
from ..core.quality.quality_controller import QualityController
from ..services.orchestrator import Orchestrator
from ..utils.json_utils import safe_extract_json_with_fallback

logger = logging.getLogger(__name__)


def extract_json_from_string(s: str) -> Optional[str]:
    """
    Extracts a JSON object from a string, even if it's embedded in other text
    or markdown code blocks.
    """
    # Look for a markdown code block
    match = re.search(r"```json\s*(\{.*?\})\s*```", s, re.DOTALL)
    if match:
        return match.group(1)

    # Look for the first '{' and the last '}'
    try:
        start = s.index('{')
        end = s.rindex('}') + 1
        return s[start:end]
    except ValueError:
        return None


def _get_context_for_new_chapter(db: Session, arc: ArcORM) -> str:
    """Helper to assemble context for a new chapter."""
    novel = arc.volume.novel
    all_chapters = [
        chapter
        for volume in novel.volumes
        for arc_item in volume.arcs
        for chapter in arc_item.chapters
    ]
    
    # 获取更详细的上下文信息
    context_parts = []
    
    # 1. 小说基本信息
    context_parts.append(f"小说标题: {novel.title}")
    context_parts.append(f"核心概念: {novel.high_level_concept}")
    
    # 2. 当前卷和情节段信息
    context_parts.append(f"当前卷: {arc.volume.title}")
    context_parts.append(f"当前情节段: {arc.title}")
    if arc.summary:
        context_parts.append(f"情节段摘要: {arc.summary}")
    
    # 3. 前面章节的详细信息
    if all_chapters:
        context_parts.append("\n=== 前面章节回顾 ===")
        # 获取最近的2-3个章节
        recent_chapters = all_chapters[-3:] if len(all_chapters) > 3 else all_chapters
        for i, chapter in enumerate(recent_chapters):
            # 使用章节在全书中的顺序编号，而不是ID
            chapter_number = len(all_chapters) - len(recent_chapters) + i + 1
            context_parts.append(f"第{chapter_number}章《{chapter.title}》:")
            if chapter.summary:
                context_parts.append(f"  摘要: {chapter.summary}")
            if chapter.content:
                # 获取章节内容的结尾部分
                content_end = chapter.content[-300:] if len(chapter.content) > 300 else chapter.content
                context_parts.append(f"  结尾: {content_end}")
    
    # 4. 当前情节段中已有章节的情况
    arc_chapters = [ch for ch in all_chapters if ch.arc_id == arc.id]
    if arc_chapters:
        context_parts.append(f"\n=== 当前情节段已有章节 ===")
        for i, chapter in enumerate(arc_chapters):
            # 计算章节在全书中的实际位置
            chapter_position = all_chapters.index(chapter) + 1
            context_parts.append(f"- 第{chapter_position}章《{chapter.title}》: {chapter.summary or '无摘要'}")
    
    # 5. 下一章节的位置信息
    next_chapter_number = len(all_chapters) + 1
    arc_chapter_number = len(arc_chapters) + 1
    context_parts.append(f"\n=== 即将创建的章节 ===")
    context_parts.append(f"这将是全书第{next_chapter_number}章，情节段《{arc.title}》的第{arc_chapter_number}章")
    
    return "\n".join(context_parts)


def create_new_chapter(db: Session, arc_id: int, config: ChapterCreateConfig) -> Chapter:
    """
    This function is complex due to its interaction with the orchestrator.
    For now, we will focus on the creation logic.
    """
    arc = arc_crud.get_arc(db, arc_id)
    if not arc:
        raise ValueError(f"Arc with id {arc_id} not found.")

    llm_service = LLMService()
    content_agent = ContentAgent(llm_service)

    context = _get_context_for_new_chapter(db, arc)
    novel_config = arc.volume.novel.config or {}

    raw_response = content_agent.execute(
        summary=config.summary or "Continue the story logically.",
        context=context,
        language=novel_config.get("language", "Chinese"),
        word_count_min=config.word_count_min or novel_config.get("word_count_min", 2000),
        word_count_max=config.word_count_max or novel_config.get("word_count_max", 4000),
        existing_title=config.title
    )

    try:
        generated_data = json.loads(raw_response)
        
        final_title = config.title or generated_data.get('title')
        if not final_title:
            total_chapters = sum(len(a.chapters) for v in arc.volume.novel.volumes for a in v.arcs)
            final_title = f"第 {total_chapters + 1} 章"

        final_summary = config.summary or generated_data.get('summary', 'AI generated summary.')
        final_content = generated_data.get('content', 'Error: AI did not return content.')

        # Create the ORM object and append it to the arc's chapter list
        # This is the correct way to create a new chapter within the session
        new_chapter = ChapterORM(
            title=final_title,
            summary=final_summary,
            content=final_content,
            arc_id=arc_id
        )
        arc.chapters.append(new_chapter)
        
        db.commit()
        # After commit, the new_chapter object is expired. We need to refresh it
        # to get the newly assigned ID and other default values.
        db.refresh(new_chapter)
        return new_chapter

    except (json.JSONDecodeError, KeyError) as e:
        print(f"Error processing LLM response in chapter_service: {e}")
        raise ValueError("Failed to create chapter due to invalid AI response.")


def _get_context_for_regenerate_chapter(db: Session, chapter: ChapterORM) -> str:
    """Helper to assemble context for regenerating a chapter."""
    arc = chapter.arc
    novel = arc.volume.novel

    # Find the index of the current chapter to find the previous one
    chapter_index = -1
    all_chapters_flat = [ch for vol in novel.volumes for arc_item in vol.arcs for ch in arc_item.chapters]
    
    # Sort chapters by ID to ensure order
    all_chapters_flat.sort(key=lambda c: c.id)

    for i, ch in enumerate(all_chapters_flat):
        if ch.id == chapter.id:
            chapter_index = i
            break
    
    last_chapter_content = ""
    if chapter_index > 0:
        prev_chapter = all_chapters_flat[chapter_index - 1]
        last_chapter_content = f"The previous chapter ('{prev_chapter.title}') ended with: {prev_chapter.content[-500:]}"
    elif chapter_index == -1:
        # This case should ideally not be hit if chapter is in the novel
        print(f"Warning: Chapter with ID {chapter.id} not found in novel's chapter list during regeneration.")

    return f"Arc Summary: {arc.summary}\n\n{last_chapter_content}"


def regenerate_chapter_content(db: Session, chapter_id: int, config: ChapterRegenerateConfig) -> Optional[ChapterORM]:
    chapter = chapter_crud.get_chapter(db, chapter_id)
    if not chapter:
        raise ValueError(f"Chapter with id {chapter_id} not found.")

    llm_service = LLMService()
    content_agent = ContentAgent(llm_service)
    
    # Get context from the chapter *before* this one
    context = _get_context_for_regenerate_chapter(db, chapter)
    novel_config = chapter.arc.volume.novel.config or {}

    # Users can provide a new summary (outline) for regeneration
    summary_for_regen = config.summary or str(chapter.summary)

    raw_response = content_agent.execute(
        summary=summary_for_regen,
        context=context,
        language=novel_config.get("language", "Chinese"),
        word_count_min=config.word_count_min or novel_config.get("word_count_min", 300),
        word_count_max=config.word_count_max or novel_config.get("word_count_max", 1000),
        existing_title=config.title or str(chapter.title)
    )

    try:
        generated_data = json.loads(raw_response)
        
        chapter.title = config.title or generated_data.get('title', chapter.title) # type: ignore
        chapter.summary = summary_for_regen # type: ignore
        chapter.content = generated_data.get('content', chapter.content) # type: ignore
        chapter.version += 1 # type: ignore
        
        db.commit()
        db.refresh(chapter)
        return chapter
    except (json.JSONDecodeError, KeyError) as e:
        print(f"Error processing LLM response in regenerate_chapter_content: {e}")
        db.rollback()
        return None

def bulk_create_chapters(db: Session, arc_id: int, config: ChapterBulkCreateConfig) -> List[Chapter]:
    created_chapters = []
    for i in range(config.count):
        print(f"Creating chapter {i + 1} of {config.count}...")
        
        # For subsequent chapters, we don't pass the summary to encourage continuation
        current_summary = config.summary if i == 0 else ""
        
        new_chapter_config = ChapterCreateConfig(
            title=f"{config.title} - Part {i + 1}" if config.title else None,
            summary=current_summary,
            word_count_min=config.word_count_min,
            word_count_max=config.word_count_max
        )
        
        new_chapter = create_new_chapter(db, arc_id, new_chapter_config)
        if new_chapter:
            created_chapters.append(new_chapter)
        else:
            print(f"Stopping bulk creation due to failure on chapter {i+1}.")
            break
            
    return created_chapters 

def create_chapter_outline(db: Session, arc_id: int, config: ChapterCreateConfig) -> Chapter:
    """
    创建章节大纲（只有标题和摘要，没有正文）- 使用智能体协调器
    """
    arc = arc_crud.get_arc(db, arc_id)
    if not arc:
        raise ValueError(f"Arc with id {arc_id} not found.")

    try:
        # 尝试使用智能体协调器
        llm_service = LLMService()
        from ..core.orchestrator.agent_coordinator import AgentCoordinator
        coordinator = AgentCoordinator(llm_service, arc.volume.novel.id)
        
        # 创建临时章节对象用于协调器
        temp_chapter = ChapterORM(
            title=config.title or "",
            summary=config.summary or "",
            content="",
            arc_id=arc_id
        )
        
        # 使用协调器创建章节大纲
        result = coordinator.create_chapter_with_coordinator(temp_chapter, auto_create_content=False)
        
        if result.get("status") == "success":
            chapter_data = result.get("chapter", {})
            final_title = chapter_data.get("title", config.title or f"第{len(arc.chapters) + 1}章")
            final_summary = chapter_data.get("summary", config.summary or "章节大纲")
        else:
            logger.warning(f"协调器创建章节大纲失败，使用传统方法: {result.get('message')}")
            # 回退到传统方法
            return _create_chapter_outline_traditional(db, arc, config)
            
    except Exception as e:
        logger.error(f"使用协调器创建章节大纲失败: {e}")
        # 回退到传统方法
        return _create_chapter_outline_traditional(db, arc, config)

    # 创建只有大纲的章节，正文为空
    new_chapter = ChapterORM(
        title=final_title,
        summary=final_summary,
        content="",  # 正文为空
        arc_id=arc_id
    )
    arc.chapters.append(new_chapter)
    
    db.commit()
    db.refresh(new_chapter)
    return new_chapter


def _create_chapter_outline_traditional(db: Session, arc, config: ChapterCreateConfig) -> Chapter:
    """传统方法创建章节大纲"""
    llm_service = LLMService()
    content_agent = ContentAgent(llm_service)

    context = _get_context_for_new_chapter(db, arc)
    novel_config = arc.volume.novel.config or {}

    # 只生成章纲，不生成正文
    raw_response = content_agent.execute_outline_only(
        summary=config.summary or "Continue the story logically.",
        context=context,
        language=novel_config.get("language", "Chinese"),
        existing_title=config.title
    )

    print(f"Raw LLM response in create_chapter_outline: {repr(raw_response)}")
    
    # 准备fallback数据
    total_chapters = sum(len(a.chapters) for v in arc.volume.novel.volumes for a in v.arcs)
    next_chapter_number = total_chapters + 1
    fallback_title = config.title or f"第{next_chapter_number}章"
    fallback_summary = config.summary or "AI生成章节大纲时遇到了问题，但故事仍将继续。"
    
    fallback_data = {
        'title': fallback_title,
        'summary': fallback_summary
    }
    
    # 使用安全的JSON解析
    generated_data = safe_extract_json_with_fallback(raw_response, fallback_data)
    
    final_title = config.title or generated_data.get('title', fallback_title)
    final_summary = config.summary or generated_data.get('summary', fallback_summary)

    # 创建只有大纲的章节，正文为空
    new_chapter = ChapterORM(
        title=final_title,
        summary=final_summary,
        content="",  # 正文为空
        arc_id=arc.id
    )
    arc.chapters.append(new_chapter)
    
    db.commit()
    db.refresh(new_chapter)
    return new_chapter


def create_chapter_content(db: Session, chapter_id: int, config: ChapterCreateConfig) -> Optional[ChapterORM]:
    """
    为已有章纲的章节创建正文内容
    """
    chapter = chapter_crud.get_chapter(db, chapter_id)
    if not chapter:
        raise ValueError(f"Chapter with id {chapter_id} not found.")

    llm_service = LLMService()
    content_agent = ContentAgent(llm_service)
    
    context = _get_context_for_new_chapter(db, chapter.arc)
    novel_config = chapter.arc.volume.novel.config or {}

    # 使用已有的章纲生成正文
    raw_response = content_agent.execute_content_only(
        summary=chapter.summary,
        context=context,
        language=novel_config.get("language", "Chinese"),
        word_count_min=config.word_count_min or novel_config.get("word_count_min", 1000),
        word_count_max=config.word_count_max or novel_config.get("word_count_max", 10000),
        title=chapter.title
    )

    # 准备fallback数据
    fallback_content = "AI生成章节内容时遇到了问题，但故事仍将继续。请稍后重试生成内容。"
    fallback_data = {
        'content': fallback_content
    }
    
    # 使用安全的JSON解析
    generated_data = safe_extract_json_with_fallback(raw_response, fallback_data)
    final_content = generated_data.get('content', fallback_content)

    # 更新章节的正文内容
    chapter.content = final_content
    
    db.commit()
    db.refresh(chapter)
    return chapter 

def create_chapter_with_coordinator(db: Session, arc_id: int, config: ChapterCreateConfig) -> Dict[str, Any]:
    """
    使用智能体协调器创建章节，包括质量控制和自动改进
    """
    arc = arc_crud.get_arc(db, arc_id)
    if not arc:
        raise ValueError(f"Arc with id {arc_id} not found.")
    
    novel = arc.volume.novel
    novel_config = novel.config or {}
    
    # 初始化智能体协调器和质量控制器
    llm_service = LLMService()
    coordinator = AgentCoordinator(llm_service, novel.id)
    quality_controller = QualityController(llm_service)
    
    # 创建模拟Arc对象用于协调器
    mock_arc = type('obj', (object,), {
        'id': arc.id,
        'title': arc.title
    })
    
    # 获取语言和字数设置
    language = novel_config.get("language", "Chinese")
    word_count_min = config.word_count_min or novel_config.get("word_count_min", 1000)
    word_count_max = config.word_count_max or novel_config.get("word_count_max", 10000)
    
    # 步骤1: 使用协调器创建章节
    logger.info(f"Creating chapter for arc: {arc.title} using coordinator")
    chapter_data = coordinator.create_chapter(mock_arc, language, word_count_min, word_count_max)
    
    # 步骤2: 创建章节ORM对象
    final_title = config.title or chapter_data.get("title", f"第 {len(arc.chapters) + 1} 章")
    final_summary = config.summary or chapter_data.get("summary", "AI generated summary.")
    final_content = chapter_data.get("content", "Error: AI did not return content.")
    
    new_chapter = ChapterORM(
        title=final_title,
        summary=final_summary,
        content=final_content,
        arc_id=arc_id
    )
    arc.chapters.append(new_chapter)
    
    db.commit()
    db.refresh(new_chapter)
    
    # 步骤3: 分析章节，提取世界状态和角色信息
    analysis_result = coordinator.analyze_chapter(new_chapter)
    
    # 步骤4: 质量评估和自动改进
    context = _get_context_for_new_chapter(db, arc)
    context_dict = {"context": context}
    
    quality_result = quality_controller.evaluate_chapter(new_chapter, context_dict)
    
    # 如果质量评估结果低于阈值，自动改进
    if quality_result.get("needs_improvement", False):
        logger.info(f"Chapter quality needs improvement, auto-improving...")
        improvement_result = quality_controller.auto_improve_chapter(
            new_chapter, 
            context_dict, 
            language, 
            word_count_min, 
            word_count_max
        )
        
        if improvement_result.get("improved", False):
            # 更新章节内容
            new_chapter.content = improvement_result["content"]
            db.commit()
            db.refresh(new_chapter)
    
    return {
        "chapter": new_chapter,
        "analysis": analysis_result,
        "quality_assessment": quality_result
    }

def auto_create_novel_section(db: Session, novel_id: int, concept: str, chapter_count: int = 3) -> Dict[str, Any]:
    """
    自动创建小说的一个部分，包括情节弧线和多个章节
    """
    novel = db.query(NovelORM).filter(NovelORM.id == novel_id).first()
    if not novel:
        raise ValueError(f"Novel with id {novel_id} not found.")
    
    novel_config = novel.config or {}
    
    # 初始化智能体协调器
    llm_service = LLMService()
    coordinator = AgentCoordinator(llm_service, novel_id)
    
    # 步骤1: 规划下一步行动
    decision = coordinator.plan_next_step(novel)
    
    results = {
        "decision": decision,
        "volumes": [],
        "arcs": [],
        "chapters": []
    }
    
    # 步骤2: 根据决策执行相应操作
    if decision == "GENERATE_NEW_VOLUME":
        # 创建新卷
        volume_title = f"第 {len(novel.volumes) + 1} 卷"
        new_volume = NovelORM.Volume(title=volume_title, novel_id=novel.id)
        novel.volumes.append(new_volume)
        db.commit()
        db.refresh(new_volume)
        results["volumes"].append(new_volume)
        
        # 为新卷创建情节弧线
        mock_volume = type('obj', (object,), {
            'id': new_volume.id,
            'title': new_volume.title
        })
        
        arc_outline = coordinator.create_arc_outline(mock_volume)
        
        # 创建情节弧线ORM对象
        new_arc = NovelORM.Arc(
            title=f"第 {len(new_volume.arcs) + 1} 情节弧线",
            summary=arc_outline,
            volume_id=new_volume.id
        )
        new_volume.arcs.append(new_arc)
        db.commit()
        db.refresh(new_arc)
        results["arcs"].append(new_arc)
        
        # 为新情节弧线创建章节
        for i in range(chapter_count):
            chapter_config = ChapterCreateConfig()
            chapter_result = create_chapter_with_coordinator(db, new_arc.id, chapter_config)
            results["chapters"].append(chapter_result["chapter"])
    
    elif decision == "GENERATE_NEW_ARC":
        # 获取最新卷
        current_volume = novel.volumes[-1] if novel.volumes else None
        if not current_volume:
            raise ValueError("No volumes found in novel.")
        
        # 为当前卷创建新情节弧线
        mock_volume = type('obj', (object,), {
            'id': current_volume.id,
            'title': current_volume.title
        })
        
        arc_outline = coordinator.create_arc_outline(mock_volume)
        
        # 创建情节弧线ORM对象
        new_arc = NovelORM.Arc(
            title=f"第 {len(current_volume.arcs) + 1} 情节弧线",
            summary=arc_outline,
            volume_id=current_volume.id
        )
        current_volume.arcs.append(new_arc)
        db.commit()
        db.refresh(new_arc)
        results["arcs"].append(new_arc)
        
        # 为新情节弧线创建章节
        for i in range(chapter_count):
            chapter_config = ChapterCreateConfig()
            chapter_result = create_chapter_with_coordinator(db, new_arc.id, chapter_config)
            results["chapters"].append(chapter_result["chapter"])
    
    else:  # GENERATE_CHAPTER
        # 获取最新情节弧线
        current_volume = novel.volumes[-1] if novel.volumes else None
        if not current_volume:
            raise ValueError("No volumes found in novel.")
        
        current_arc = current_volume.arcs[-1] if current_volume.arcs else None
        if not current_arc:
            raise ValueError("No arcs found in current volume.")
        
        # 为当前情节弧线创建新章节
        for i in range(chapter_count):
            chapter_config = ChapterCreateConfig()
            chapter_result = create_chapter_with_coordinator(db, current_arc.id, chapter_config)
            results["chapters"].append(chapter_result["chapter"])
    
    return results

def analyze_novel_quality(db: Session, novel_id: int) -> Dict[str, Any]:
    """
    分析小说质量并提供改进建议
    """
    novel = db.query(NovelORM).filter(NovelORM.id == novel_id).first()
    if not novel:
        raise ValueError(f"Novel with id {novel_id} not found.")
    
    # 初始化质量控制器
    llm_service = LLMService()
    quality_controller = QualityController(llm_service)
    
    # 分析小说质量
    analysis_result = quality_controller.evaluate_novel(novel)
    
    return analysis_result

def create_chapter_content(db: Session, chapter_id: int, config: ChapterCreateConfig) -> Optional[ChapterORM]:
    """
    为已有章纲的章节创建正文内容，并进行质量控制
    """
    chapter = chapter_crud.get_chapter(db, chapter_id)
    if not chapter:
        raise ValueError(f"Chapter with id {chapter_id} not found.")

    llm_service = LLMService()
    content_agent = ContentAgent(llm_service)
    quality_controller = QualityController(llm_service)
    
    context = _get_context_for_new_chapter(db, chapter.arc)
    novel_config = chapter.arc.volume.novel.config or {}

    # 使用已有的章纲生成正文
    raw_response = content_agent.execute_content_only(
        summary=chapter.summary,
        context=context,
        language=novel_config.get("language", "Chinese"),
        word_count_min=config.word_count_min or novel_config.get("word_count_min", 1000),
        word_count_max=config.word_count_max or novel_config.get("word_count_max", 10000),
        title=chapter.title
    )

    # 准备fallback数据
    fallback_content = "AI生成章节内容时遇到了问题，但故事仍将继续。请稍后重试生成内容。"
    fallback_data = {
        'content': fallback_content
    }
    
    # 使用安全的JSON解析
    generated_data = safe_extract_json_with_fallback(raw_response, fallback_data)
    final_content = generated_data.get('content', fallback_content)

    # 更新章节的正文内容
    chapter.content = final_content
    
    # 质量评估和自动改进
    context_dict = {"context": context}
    quality_result = quality_controller.evaluate_chapter(chapter, context_dict)
    
    # 如果质量评估结果低于阈值，自动改进
    if quality_result.get("needs_improvement", False):
        logger.info(f"Chapter quality needs improvement, auto-improving...")
        improvement_result = quality_controller.auto_improve_chapter(
            chapter, 
            context_dict, 
            novel_config.get("language", "Chinese"), 
            config.word_count_min or novel_config.get("word_count_min", 1000),
            config.word_count_max or novel_config.get("word_count_max", 10000)
        )
        
        if improvement_result.get("improved", False):
            # 更新章节内容
            chapter.content = improvement_result["content"]
    
    db.commit()
    db.refresh(chapter)
    return chapter
