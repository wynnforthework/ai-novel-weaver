from sqlalchemy.orm import Session
from .. import crud
from ..services.orchestrator import Orchestrator
from ..services.llm_service import LLMService

def kickstart_novel_creation(db: Session, *, novel_id: int):
    """
    Initiates the creation process for a new novel.
    """
    novel = crud.novel.get_novel(db, novel_id=novel_id)
    if not novel:
        return None

    # Ensure the novel is empty before kickstarting
    if novel.volumes:
        return {"error": "Novel already has content."}

    llm_service = LLMService()
    orchestrator = Orchestrator(novel=novel, llm_service=llm_service)
    
    new_chapter = orchestrator.kickstart_novel()
    
    if new_chapter:
        crud.novel.update_novel(db, novel=novel)
        return novel # Return the entire updated novel object
        
    return None 