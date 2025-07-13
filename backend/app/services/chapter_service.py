from typing import List
from sqlalchemy.orm import Session
from ..schemas.novel import ChapterCreateConfig, ChapterRegenerateConfig, Chapter, ChapterBulkCreateConfig
from ..services.orchestrator import Orchestrator
from ..crud import chapter as chapter_crud, arc as arc_crud
from ..db.models.novel import Novel as NovelORM
from .llm_service import LLMService


def create_new_chapter(db: Session, arc_id: int, config: ChapterCreateConfig) -> Chapter:
    arc = arc_crud.get_arc(db, arc_id)
    if not arc:
        raise ValueError(f"Arc with id {arc_id} not found.")
    
    orchestrator = Orchestrator(novel=arc.volume.novel, llm_service=LLMService())
    new_chapter = orchestrator.generate_new_chapter_for_arc(arc=arc, config_override=config)
    
    db.commit()
    db.refresh(new_chapter)
    return new_chapter

def regenerate_chapter_content(db: Session, chapter_id: int, config: ChapterRegenerateConfig) -> Chapter:
    chapter = chapter_crud.get_chapter(db, chapter_id)
    if not chapter:
        raise ValueError(f"Chapter with id {chapter_id} not found.")
        
    orchestrator = Orchestrator(novel=chapter.arc.volume.novel, llm_service=LLMService())
    updated_chapter = orchestrator.regenerate_chapter_content(chapter=chapter, config_override=config)

    db.commit()
    db.refresh(updated_chapter)
    return updated_chapter

def bulk_create_chapters(db: Session, arc_id: int, config: ChapterBulkCreateConfig) -> List[Chapter]:
    arc = arc_crud.get_arc(db, arc_id)
    if not arc:
        raise ValueError(f"Arc with id {arc_id} not found.")

    created_chapters = []
    orchestrator = Orchestrator(novel=arc.volume.novel, llm_service=LLMService())

    for i in range(config.count):
        print(f"Creating chapter {i + 1} of {config.count}...")

        current_config = ChapterCreateConfig(
            title=f"{config.title} - Part {i + 1}" if config.title else None,
            summary=config.summary if i == 0 else None, # Only use summary for the first chapter
            word_count_min=config.word_count_min,
            word_count_max=config.word_count_max,
        )

        new_chapter = orchestrator.generate_new_chapter_for_arc(arc=arc, config_override=current_config)
        
        if new_chapter:
            created_chapters.append(new_chapter)
        else:
            print(f"Failed to create chapter {i + 1}. Halting bulk creation.")
            break
            
    db.commit()
    # Refresh each chapter to get the latest state from the DB
    for chapter in created_chapters:
        db.refresh(chapter)

    return created_chapters 