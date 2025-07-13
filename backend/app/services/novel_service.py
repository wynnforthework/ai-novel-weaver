from sqlalchemy.orm import Session
from .. import crud
from ..services.orchestrator import Orchestrator
from ..services.llm_service import LLMService
from ..db.models.novel import Novel as NovelORM

def kickstart_novel(db: Session, novel: NovelORM):
    """
    Initiates the creation process for a new novel.
    """
    if novel.volumes:
        raise Exception("Novel already has content.")

    llm_service = LLMService()
    orchestrator = Orchestrator(novel=novel, llm_service=llm_service)
    
    updated_novel = orchestrator.kickstart_novel()
    
    if updated_novel:
        # The orchestrator modifies the novel object in place.
        # We need to add it to the session to track changes and commit.
        db.add(updated_novel)
        db.commit()
        db.refresh(updated_novel)
        return updated_novel
        
    return None 