from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ...schemas.novel import Novel, NovelCreate, NovelConfig, NovelDeleteResponse
from ...crud import novel as novel_crud
from ...db.session import SessionLocal
from ...services import novel_service
from ...services.orchestrator import Orchestrator
from ...services.llm_service import LLMService
from ...core.agents.analysis import NovelAnalysisAgent


router = APIRouter()

# Dependency for getting a DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/", response_model=List[Novel])
def read_novels(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Retrieve all novels.
    """
    novels = novel_crud.get_novels(db, skip=skip, limit=limit)
    return novels

@router.post("/", response_model=Novel)
def create_novel(novel: NovelCreate, db: Session = Depends(get_db)):
    """
    Create a new novel.
    """
    return novel_crud.create_novel(db=db, novel=novel)

@router.post("/{novel_id}/kickstart", response_model=Novel)
def kickstart_novel(novel_id: int, db: Session = Depends(get_db)):
    """
    For a new novel, generate the first volume, arc, and chapter.
    """
    updated_novel = novel_service.kickstart_novel_creation(db=db, novel_id=novel_id)
    if updated_novel is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Novel with id {novel_id} not found."
        )
    if isinstance(updated_novel, dict) and "error" in updated_novel:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=updated_novel["error"]
        )
    return updated_novel

@router.get("/{novel_id}", response_model=Novel)
def read_novel(novel_id: int, db: Session = Depends(get_db)):
    """
    Retrieve a single novel by its ID.
    """
    db_novel = novel_crud.get_novel(db, novel_id=novel_id)
    if db_novel is None:
        raise HTTPException(status_code=404, detail="Novel not found")
    return db_novel

@router.put("/{novel_id}/config", response_model=Novel)
def update_novel_config(novel_id: int, config: NovelConfig, db: Session = Depends(get_db)):
    """
    Update the configuration for a specific novel.
    """
    db_novel = novel_crud.update_novel_config(db=db, novel_id=novel_id, config=config)
    if db_novel is None:
        raise HTTPException(status_code=404, detail="Novel not found")
    return db_novel


@router.post("/{novel_id}/analyze-blueprint")
def analyze_novel_blueprint(novel_id: int, db: Session = Depends(get_db)):
    """
    Analyzes the entire novel for narrative consistency and quality.
    """
    db_novel = novel_crud.get_novel(db, novel_id=novel_id)
    if db_novel is None:
        raise HTTPException(status_code=404, detail="Novel not found")
    
    try:
        llm_service = LLMService()
        agent = NovelAnalysisAgent(llm_service)
        analysis = agent.execute(novel=db_novel)
        if "error" in analysis:
             raise HTTPException(status_code=500, detail=analysis["error"])
        return analysis
    except Exception as e:
        print(f"Error during novel analysis: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to analyze novel: {e}")

@router.delete("/{novel_id}", response_model=NovelDeleteResponse)
def delete_novel(novel_id: int, db: Session = Depends(get_db)):
    """
    Delete a novel by its ID.
    """
    deleted_novel = novel_crud.delete_novel(db=db, novel_id=novel_id)
    if deleted_novel is None:
        raise HTTPException(status_code=404, detail="Novel not found")
    return {"message": "Novel deleted successfully", "novel_id": novel_id} 