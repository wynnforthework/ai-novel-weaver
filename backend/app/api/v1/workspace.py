from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import List, Dict, Any
import json

from ...db.session import SessionLocal
from ...services.llm_service import LLMService
from ...core.agents.blueprint import StoryBlueprintAgent
from ...schemas.inspiration import Inspiration, InspirationCreate
from ...crud import inspiration as inspiration_crud
from ...schemas.novel import Novel
from ...crud import novel as novel_crud
from ...core.agents.config_architect import ConfigArchitectAgent
from ...utils.json_utils import extract_json_from_string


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

# Create a function to get LLMService instance with latest settings
def get_llm_service_instance():
    """获取配置了最新设置的LLM服务实例"""
    from ...services.llm_service import get_llm_service_with_settings
    return get_llm_service_with_settings()

class InspirationRequest(BaseModel):
    idea: str

class UpdateConfigRequest(BaseModel):
    prompt: str
    config: Dict[str, Any]

@router.post("/generate-inspiration", response_model=Inspiration)
def generate_inspiration(request: InspirationRequest, db: Session = Depends(get_db)):
    """
    Generates a full novel blueprint from a simple user idea and saves it.
    """
    try:
        llm_service = get_llm_service_instance()
        agent = StoryBlueprintAgent(llm_service)
        blueprint = agent.execute(concept=request.idea)
        
        inspiration_data = InspirationCreate(idea=request.idea, blueprint=blueprint)
        db_inspiration = inspiration_crud.create_inspiration(db=db, inspiration=inspiration_data)

        return db_inspiration
    except Exception as e:
        print(f"Error during inspiration generation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate inspiration: {e}"
        )

@router.post("/update-config-with-ai")
def update_config_with_ai(request: UpdateConfigRequest):
    """
    Updates the novel configuration JSON based on a user prompt using an AI agent.
    """
    try:
        llm_service = get_llm_service_instance()
        agent = ConfigArchitectAgent(llm_service)
        result_str = agent.execute(user_command=request.prompt, current_config=request.config)
        
        # First, try to parse the string directly.
        try:
            return json.loads(result_str)
        except json.JSONDecodeError:
            # If direct parsing fails, use our robust extractor.
            extracted_json = extract_json_from_string(result_str)
            if extracted_json:
                return extracted_json
            else:
                # If even the extractor fails, then the data is truly malformed.
                print(f"Failed to decode or extract JSON from agent response: {result_str}")
                raise HTTPException(status_code=500, detail="AI agent returned malformed data.")

    except Exception as e:
        # Catch any other exceptions during agent execution.
        raise HTTPException(status_code=500, detail=f"Failed to update config with AI: {str(e)}")


@router.get("/inspirations", response_model=List[Inspiration])
def get_all_inspirations(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Retrieves all saved inspirations.
    """
    inspirations = inspiration_crud.get_inspirations(db, skip=skip, limit=limit)
    return inspirations


@router.post("/run-cycle/{novel_id}", response_model=Novel)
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
    orchestrator = Orchestrator(novel=novel_orm, llm_service=get_llm_service_instance())

    # 3. Run the creation cycle. The orchestrator modifies the novel_orm object in place.
    orchestrator.run_cycle()

    # 4. The novel_orm object is now "dirty". We commit the changes to the database.
    updated_novel = novel_crud.update_novel(db, novel=novel_orm)
    
    return updated_novel 