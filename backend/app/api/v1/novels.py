from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ...schemas.novel import Novel, NovelCreate, NovelConfig, NovelDeleteResponse
from ...crud import novel as novel_crud
from ...db.session import get_db
from ...services import novel_service
from ...services.orchestrator import Orchestrator
from ...services.llm_service import LLMService
from ...core.agents.analysis import NovelAnalysisAgent


router = APIRouter()

@router.get("/", response_model=List[Novel])
async def read_novels(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    """
    Retrieve all novels.
    """
    novels = await novel_crud.get_novels(db, skip=skip, limit=limit)
    return novels

@router.post("/", response_model=Novel)
async def create_novel(novel: NovelCreate, db: AsyncSession = Depends(get_db)):
    """
    Create a new novel.
    """
    return await novel_crud.create_novel(db=db, novel=novel)


@router.get("/{novel_id}", response_model=Novel)
async def read_novel(novel_id: int, db: AsyncSession = Depends(get_db)):
    """
    Retrieve a single novel by its ID.
    """
    db_novel = await novel_crud.get_novel(db, novel_id=novel_id)
    if db_novel is None:
        raise HTTPException(status_code=404, detail="Novel not found")
    return db_novel


@router.put("/{novel_id}/config", response_model=Novel)
async def update_novel_config(novel_id: int, config: NovelConfig, db: AsyncSession = Depends(get_db)):
    """
    Update a novel's configuration.
    """
    db_novel = await novel_crud.update_novel_config(db, novel_id=novel_id, config=config)
    if db_novel is None:
        raise HTTPException(status_code=404, detail="Novel not found")
    return db_novel



@router.post("/{novel_id}/analyze-blueprint")
async def analyze_novel_blueprint(novel_id: int, db: AsyncSession = Depends(get_db)):
    """
    Analyzes the entire novel for narrative consistency and quality.
    """
    db_novel = await novel_crud.get_novel(db, novel_id=novel_id)
    if db_novel is None:
        raise HTTPException(status_code=404, detail="Novel not found")
    
    try:
        llm_service = LLMService()
        agent = NovelAnalysisAgent(llm_service)
        analysis = await agent.execute(novel=db_novel)
        if "error" in analysis:
             raise HTTPException(status_code=500, detail=analysis["error"])
        return analysis
    except Exception as e:
        print(f"Error during novel analysis: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to analyze novel: {e}")

@router.delete("/{novel_id}", response_model=NovelDeleteResponse)
async def delete_novel(novel_id: int, db: AsyncSession = Depends(get_db)):
    """
    Delete a novel by its ID.
    """
    deleted_novel_id = await novel_crud.delete_novel(db=db, novel_id=novel_id)
    if deleted_novel_id is None:
        raise HTTPException(status_code=404, detail="Novel not found")
    return {"message": "Novel deleted successfully", "novel_id": deleted_novel_id}


@router.post("/{novel_id}/kickstart")
async def kickstart_novel(novel_id: int, db: AsyncSession = Depends(get_db)):
    db_novel = await novel_crud.get_novel(db, novel_id=novel_id)
    if db_novel is None:
        raise HTTPException(status_code=404, detail="Novel not found")

    try:
        updated_novel = await novel_service.kickstart_novel(db, db_novel)
        return {"message": "Novel kickstarted successfully", "novel": Novel.from_orm(updated_novel).model_dump()}
    except Exception as e:
        # Consider logging the exception details
        raise HTTPException(status_code=500, detail=str(e)) 