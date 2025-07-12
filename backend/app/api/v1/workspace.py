from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ... import schemas
from ...crud import novel as novel_crud
from ...db.session import SessionLocal
from ...services.orchestrator import Orchestrator
from ...services.llm_service import LLMService

router = APIRouter()

# --- Dependency Injection ---
def get_db():
    """
    Dependency to get a DB session for each request.
    Ensures the session is always closed after the request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Create a single LLMService instance to be shared across the application.
llm_service_instance = LLMService()

@router.post("/run-cycle/{novel_id}", response_model=schemas.novel.Novel)
def run_creation_cycle(novel_id: int, db: Session = Depends(get_db)):
    """
    Runs a single creation cycle for a specific novel.
    - Loads the novel from the DB.
    - Runs the orchestrator.
    - Saves the changes back to the DB.
    """
    # 1. Load the novel from the database
    novel_orm = novel_crud.get_or_create_novel(db, novel_id=novel_id)
    
    # 2. Initialize the orchestrator with the loaded novel data
    # Note: We pass the ORM model directly to the orchestrator
    orchestrator = Orchestrator(novel=novel_orm, llm_service=llm_service_instance)

    # 3. Run the creation cycle. The orchestrator modifies the novel_orm object in place.
    orchestrator.run_cycle()

    # 4. The novel_orm object is now "dirty". We commit the changes to the database.
    updated_novel = novel_crud.update_novel(db, novel=novel_orm)
    
    return updated_novel 