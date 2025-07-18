from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import asyncio

from ...schemas.novel import Novel, NovelCreate, NovelConfig, NovelDeleteResponse, IdeaExpansionRequest
from ...crud import novel as novel_crud
from ...db.session import SessionLocal
from ...services import novel_service
from ...services.llm_service import LLMService
from ...agents.orchestrator import PipelineOrchestrator
from ...agents.base import AgentContext
from fastapi.concurrency import run_in_threadpool

from ...services.idea_expansion_service import IdeaExpansionService
from pydantic import BaseModel

router = APIRouter()

# --- Unified Dependency Injection ---
def get_db():
    """
    Dependency to get a synchronous DB session for each request.
    """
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
    try:
        return novel_crud.get_novels(db, skip=skip, limit=limit)
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve novels: {str(e)}"
        )

@router.post("/", response_model=Novel, status_code=status.HTTP_201_CREATED)
def create_novel(novel: NovelCreate, db: Session = Depends(get_db)):
    """
    Create a new novel and kickstart its initial content generation.
    This is a long-running operation that involves LLM calls. The entire
    process is wrapped in a single database transaction.
    """
    try:
        # 1. Create the initial novel entry in the database (but don't commit).
        # The flush operation ensures we get an ID for the new novel.
        db_novel = novel_crud.create_novel(db=db, novel=novel)
        
        # 2. Kickstart the novel content generation. This modifies the db_novel
        # object in memory, adding volumes and arcs.
        updated_novel = novel_service.kickstart_novel(db, db_novel)

        # 3. Now, commit the single transaction. All changes (the new novel,
        # new volume, new arc) are saved to the database at once.
        db.commit()
        db.refresh(updated_novel)
        
        return updated_novel

    except Exception as e:
        # If any step fails, roll back the entire transaction.
        db.rollback()
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail=f"An error occurred during novel creation: {str(e)}"
        )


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
    Update a novel's configuration.
    """
    db_novel = novel_crud.update_novel_config(db, novel_id=novel_id, config=config)
    if db_novel is None:
        raise HTTPException(status_code=404, detail="Novel not found")
    return db_novel


@router.post("/{novel_id}/analyze-blueprint")
async def analyze_novel_blueprint(novel_id: int, db: Session = Depends(get_db)):
    """
    Analyzes the entire novel for narrative consistency and quality.
    This remains async to show how threadpool works in an async context.
    """
    db_novel = novel_crud.get_novel(db, novel_id=novel_id)
    if db_novel is None:
        raise HTTPException(status_code=404, detail="Novel not found")
    
    try:
        def analysis_task():
            llm_service = LLMService()
            orchestrator = PipelineOrchestrator(novel_id, llm_service)
            context = AgentContext(
                novel_id=novel_id,
                current_volume=None,
                current_arc=None,
                current_chapter=None,
                additional_context={}
            )
            return orchestrator.generate_chapter_with_quality_loop(context)

        analysis = await run_in_threadpool(analysis_task)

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
    deleted_novel_id = novel_crud.delete_novel(db=db, novel_id=novel_id)
    if deleted_novel_id is None:
        raise HTTPException(status_code=404, detail="Novel not found")
    return {"message": "Novel deleted successfully", "novel_id": deleted_novel_id}


@router.post("/{novel_id}/kickstart")
def kickstart_novel_endpoint(novel_id: int, db: Session = Depends(get_db)):
    """
    Manually kickstarts a novel. The main creation flow now does this automatically.
    This endpoint can be used for re-generating or for testing.
    """
    db_novel = novel_crud.get_novel(db, novel_id=novel_id)
    if db_novel is None:
        raise HTTPException(status_code=404, detail="Novel not found")

    try:
        updated_novel = novel_service.kickstart_novel(db, db_novel)
        return {"message": "Novel kickstarted successfully", "novel": Novel.from_orm(updated_novel).model_dump()}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e)) 

@router.get("/debug/simple", response_model=List[dict])
def read_novels_simple(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Retrieve all novels with complete data structure for debugging.
    """
    try:
        novels = db.query(novel_crud.models.Novel).offset(skip).limit(limit).all()
        result = []
        for novel in novels:
            # Load volumes
            volumes = db.query(novel_crud.models.Volume).filter(novel_crud.models.Volume.novel_id == novel.id).all()
            volumes_data = []
            for volume in volumes:
                # Load arcs for each volume
                arcs = db.query(novel_crud.models.Arc).filter(novel_crud.models.Arc.volume_id == volume.id).all()
                arcs_data = []
                for arc in arcs:
                    # Load chapters for each arc
                    chapters = db.query(novel_crud.models.Chapter).filter(novel_crud.models.Chapter.arc_id == arc.id).all()
                    chapters_data = []
                    for chapter in chapters:
                        chapters_data.append({
                            "id": chapter.id,
                            "title": chapter.title,
                            "summary": chapter.summary,
                            "content": chapter.content,
                            "version": chapter.version
                        })
                    arcs_data.append({
                        "id": arc.id,
                        "title": arc.title,
                        "summary": arc.summary,
                        "chapters": chapters_data
                    })
                volumes_data.append({
                    "id": volume.id,
                    "title": volume.title,
                    "summary": volume.summary,
                    "blueprint": volume.blueprint,
                    "arcs": arcs_data
                })
            
            result.append({
                "id": novel.id,
                "title": novel.title,
                "high_level_concept": novel.high_level_concept,
                "config": novel.config,
                "volumes": volumes_data
            })
        return result
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve novels: {str(e)}"
        ) 

@router.post("/{novel_id}/expand-idea")
async def expand_idea(novel_id: int,request: IdeaExpansionRequest,db: Session = Depends(get_db)
):
    """扩展创意想法"""
    try:
        # 检查小说是否存在
        novel = db.query(novel_crud.models.Novel).filter(novel_crud.models.Novel.id==novel_id).first()
        if not novel:
            raise HTTPException(status_code=404, detail="Novel not found")
        
        # 创建服务实例
        service = IdeaExpansionService()
        
        # 扩展创意
        result = await service.expand_idea(
            idea=request.idea,
            genre=request.genre,
            style=request.style,
            novel_id=novel_id
        )
        
        return result
        
    except Exception as e:
        print(f"创意扩展失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{novel_id}/idea-templates")
async def get_idea_templates(novel_id: int):
    """获取创意模板"""
    try:
        service = IdeaExpansionService()
        templates = await service.get_idea_templates()
        return {"templates": templates}
    except Exception as e:
        print(f"获取创意模板失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))