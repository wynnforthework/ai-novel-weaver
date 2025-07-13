from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session

from ...schemas.novel import Novel, NovelCreate, NovelConfig, NovelDeleteResponse
from ...crud import novel as novel_crud
from ...db.session import SessionLocal
from ...services import novel_service
from ...services.llm_service import LLMService
from ...core.agents.analysis import NovelAnalysisAgent
from fastapi.concurrency import run_in_threadpool

router = APIRouter()

# Dependency for getting an async DB session
async def get_db():
    # This async get_db is kept for other routes that are properly async
    # but we need to ensure the engine is async for this to work
    # For now, let's assume the session handling needs to be unified
    # Given the mix, let's create two dependencies
    db = SessionLocal() # This will be a sync session from a sync engine
    try:
        yield db
    finally:
        db.close()

# Dependency for getting a synchronous DB session
def get_sync_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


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
        def analysis_task():
            llm_service = LLMService()
            agent = NovelAnalysisAgent(llm_service)
            return agent.execute(novel=db_novel)

        analysis = await run_in_threadpool(analysis_task)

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
    """
    Kickstarts a novel by generating the first volume and arc.
    This process involves synchronous, blocking I/O (LLM calls), so it's run
    in a thread pool to avoid blocking the main async event loop.
    """
    db_novel = await novel_crud.get_novel(db, novel_id=novel_id)
    if db_novel is None:
        raise HTTPException(status_code=404, detail="Novel not found")

    try:
        # Use a synchronous session for the synchronous orchestrator code
        sync_db = SessionLocal()
        # The novel object needs to be associated with the sync session
        sync_novel = sync_db.merge(db_novel)
        
        updated_novel = await run_in_threadpool(novel_service.kickstart_novel, sync_db, sync_novel)
        
        # The novel object is modified by the service, let's convert it back to the schema model
        return {"message": "Novel kickstarted successfully", "novel": Novel.from_orm(updated_novel).model_dump()}
    except Exception as e:
        # It's good practice to log the exception
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        sync_db.close() 