from sqlalchemy.orm import Session
from .. import crud
from ..schemas.novel import ChapterRegenerateConfig, ChapterCreateConfig
from ..services.orchestrator import Orchestrator
from ..services.llm_service import LLMService

def regenerate_chapter(db: Session, *, chapter_id: int, config: ChapterRegenerateConfig):
    """
    Regenerates a chapter's content and optionally updates its title and summary.
    """
    chapter = crud.chapter.get_chapter(db, chapter_id=chapter_id)
    if not chapter:
        return None

    novel = chapter.arc.volume.novel
    
    llm_service = LLMService()
    orchestrator = Orchestrator(novel=novel, llm_service=llm_service)

    regenerated_chapter = orchestrator.regenerate_chapter_content(
        chapter=chapter,
        config_override=config
    )

    if regenerated_chapter:
        crud.novel.update_novel(db, novel=novel)
        return regenerated_chapter
        
    return None

def generate_and_add_chapter(db: Session, *, arc_id: int, config: ChapterCreateConfig):
    """
    Generates a new chapter for a given arc and adds it to the database.
    """
    arc = crud.arc.get_arc(db, arc_id=arc_id)
    if not arc:
        return None

    novel = arc.volume.novel
    
    llm_service = LLMService()
    orchestrator = Orchestrator(novel=novel, llm_service=llm_service)
    
    # This method will need to be created in the orchestrator
    new_chapter = orchestrator.generate_new_chapter_for_arc(arc=arc, config_override=config)
    
    if new_chapter:
        # The orchestrator might have already added it to the session,
        # but we ensure it's saved.
        crud.novel.update_novel(db, novel=novel)
        return new_chapter
        
    return None 