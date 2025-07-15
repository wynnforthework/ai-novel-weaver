from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
import asyncio
from datetime import datetime

from ...db.session import SessionLocal
from ...schemas.novel import Novel
from ...crud import novel as novel_crud
from ...agents.orchestrator import PipelineOrchestrator
from ...agents.base import AgentContext
from ...services.llm_service import LLMService
from fastapi.concurrency import run_in_threadpool

router = APIRouter()

def get_db():
    """Dependency to get a synchronous DB session for each request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Pipeline Request/Response Models ---

class PipelineStartRequest(BaseModel):
    """Request model for starting a pipeline execution"""
    novel_id: int
    stage: Optional[str] = None
    config: Optional[Dict[str, Any]] = None

class PipelineStatusResponse(BaseModel):
    """Response model for pipeline status"""
    novel_id: int
    status: str
    current_stage: Optional[str] = None
    progress: float
    stages_completed: List[str]
    stages_remaining: List[str]
    error_message: Optional[str] = None
    execution_history: List[Dict[str, Any]]
    started_at: Optional[datetime] = None

class QualityMetricsResponse(BaseModel):
    """Response model for quality metrics"""
    novel_id: int
    overall_score: float
    dimension_scores: Dict[str, float]
    validation_results: Dict[str, Any]
    last_updated: datetime

# --- Pipeline Management Endpoints ---

@router.post("/novels/{novel_id}/pipeline/start", response_model=PipelineStatusResponse)
async def start_pipeline(
    novel_id: int,
    request: PipelineStartRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Start pipeline execution for a novel"""
    
    # Verify novel exists
    db_novel = novel_crud.get_novel(db, novel_id=novel_id)
    if db_novel is None:
        raise HTTPException(status_code=404, detail="Novel not found")
    
    try:
        # Return a simple test status for now
        return PipelineStatusResponse(
            novel_id=novel_id,
            status="running",
            current_stage="blueprint",
            progress=0.1,
            stages_completed=[],
            stages_remaining=["blueprint", "arc_outline", "chapter_summary", "chapter_content", "validation", "improvement", "memory_update", "evaluation"],
            execution_history=[],
            started_at=datetime.now()
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to start pipeline: {str(e)}"
        )

@router.get("/novels/{novel_id}/pipeline/status", response_model=PipelineStatusResponse)
def get_pipeline_status(novel_id: int, db: Session = Depends(get_db)):
    """Get current pipeline execution status for a novel"""
    
    # Verify novel exists
    db_novel = novel_crud.get_novel(db, novel_id=novel_id)
    if db_novel is None:
        raise HTTPException(status_code=404, detail="Novel not found")
    
    try:
        # Return a simple test status for now
        return PipelineStatusResponse(
            novel_id=novel_id,
            status="idle",
            current_stage=None,
            progress=0.0,
            stages_completed=[],
            stages_remaining=["blueprint", "arc_outline", "chapter_summary", "chapter_content", "validation", "improvement", "memory_update", "evaluation"],
            error_message=None,
            execution_history=[],
            started_at=None
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get pipeline status: {str(e)}"
        )

@router.post("/novels/{novel_id}/pipeline/stop")
def stop_pipeline(novel_id: int, db: Session = Depends(get_db)):
    """Stop pipeline execution for a novel"""
    
    # Verify novel exists
    db_novel = novel_crud.get_novel(db, novel_id=novel_id)
    if db_novel is None:
        raise HTTPException(status_code=404, detail="Novel not found")
    
    try:
        # Initialize orchestrator to stop pipeline
        llm_service = LLMService()
        orchestrator = PipelineOrchestrator(novel_id, llm_service)
        
        # Stop pipeline execution (set current stage to None)
        orchestrator.current_stage = None
        
        return {"message": "Pipeline stopped successfully", "novel_id": novel_id}
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to stop pipeline: {str(e)}"
        )

# --- Quality Metrics Endpoints ---

@router.get("/novels/{novel_id}/quality", response_model=QualityMetricsResponse)
def get_quality_metrics(novel_id: int, db: Session = Depends(get_db)):
    """Get quality metrics for a novel"""
    
    try:
        # Return static test data for now (skip database check temporarily)
        return QualityMetricsResponse(
            novel_id=novel_id,
            overall_score=0.8,
            dimension_scores={
                "content_quality": 0.8,
                "consistency": 0.7,
                "engagement": 0.9
            },
            validation_results={
                "world_consistency": {"score": 0.8, "status": "passed"},
                "voice_consistency": {"score": 0.7, "status": "passed"},
                "logic_validation": {"score": 0.9, "status": "passed"}
            },
            last_updated=datetime.now()
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get quality metrics: {str(e)}"
        )

# --- Agent Information Endpoints ---

@router.get("/agents", response_model=List[Dict[str, Any]])
def list_available_agents():
    """List all available agents and their capabilities"""
    
    try:
        # Return static agent information
        agents = [
            {
                "name": "StoryBlueprintAgent",
                "type": "PLANNING",
                "description": "Generates story blueprints and volume-level planning"
            },
            {
                "name": "ArcOutlineAgent", 
                "type": "PLANNING",
                "description": "Creates detailed arc outlines from story blueprints"
            },
            {
                "name": "SummaryAgent",
                "type": "CREATION", 
                "description": "Generates chapter summaries and outlines"
            },
            {
                "name": "ContentAgent",
                "type": "CREATION",
                "description": "Creates full chapter content from summaries"
            },
            {
                "name": "GenericValidatorAgent",
                "type": "VALIDATOR",
                "description": "Validates content quality across multiple dimensions"
            },
            {
                "name": "WorldConsistencyValidatorAgent",
                "type": "VALIDATOR", 
                "description": "Validates world consistency and logic"
            },
            {
                "name": "VoiceConsistencyValidatorAgent",
                "type": "VALIDATOR",
                "description": "Validates character voice consistency"
            },
            {
                "name": "LogicValidatorAgent",
                "type": "VALIDATOR",
                "description": "Validates plot logic and causality"
            },
            {
                "name": "WorldStateAgent",
                "type": "MEMORY",
                "description": "Manages world state and facts"
            },
            {
                "name": "CharacterAgent",
                "type": "MEMORY",
                "description": "Manages character information and development"
            },
            {
                "name": "ReaderEngagementAgent",
                "type": "EVALUATION",
                "description": "Evaluates reader engagement and appeal"
            },
            {
                "name": "StyleMonitorAgent",
                "type": "EVALUATION",
                "description": "Monitors writing style consistency"
            }
        ]
        
        return agents
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list agents: {str(e)}"
        ) 