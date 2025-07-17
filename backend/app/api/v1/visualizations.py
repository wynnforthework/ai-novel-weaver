"""
API endpoints for visualizations.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from sqlalchemy.orm import Session

from ...db.session import get_db
from ...schemas.visualization import (
    VisualizationRequest,
    VisualizationResponse,
    VisualizationExportRequest,
    VisualizationExportResponse,
    VisualizationShareRequest,
    VisualizationShareResponse,
    VisualizationPreview
)
from ..endpoints.visualizations import (
    generate_visualization,
    export_visualization,
    share_visualization,
    get_recent_visualizations,
    get_visualization_file,
    get_export_file,
    get_shared_file
)

router = APIRouter()

@router.post("/{novel_id}/{visualization_type}", response_model=VisualizationResponse)
async def create_visualization(
    novel_id: int,
    visualization_type: str,
    request: VisualizationRequest,
    db: Session = Depends(get_db)
):
    """
    Generate a visualization for a novel.
    """
    return await generate_visualization(novel_id, visualization_type, request, db)

@router.post("/{novel_id}/{visualization_type}/export", response_model=VisualizationExportResponse)
async def create_visualization_export(
    novel_id: int,
    visualization_type: str,
    request: VisualizationExportRequest,
    db: Session = Depends(get_db)
):
    """
    Export a visualization to a specific format.
    """
    return await export_visualization(novel_id, visualization_type, request, db)

@router.post("/{novel_id}/{visualization_type}/share", response_model=VisualizationShareResponse)
async def create_visualization_share(
    novel_id: int,
    visualization_type: str,
    request: VisualizationShareRequest,
    db: Session = Depends(get_db)
):
    """
    Share a visualization.
    """
    return await share_visualization(novel_id, visualization_type, request, db)

@router.get("/recent", response_model=List[VisualizationPreview])
async def list_recent_visualizations(
    limit: int = Query(10, ge=1, le=50),
    novel_id: Optional[int] = None,
    visualization_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Get recent visualizations.
    """
    return await get_recent_visualizations(limit, novel_id, visualization_type, db)

@router.get("/files/{path:path}")
async def serve_visualization_file(path: str):
    """
    Get a visualization file.
    """
    return await get_visualization_file(path)

@router.get("/exports/{path:path}")
async def serve_export_file(path: str):
    """
    Get an exported visualization file.
    """
    return await get_export_file(path)

@router.get("/shared/{path:path}")
async def serve_shared_file(path: str):
    """
    Get a shared visualization file.
    """
    return await get_shared_file(path)