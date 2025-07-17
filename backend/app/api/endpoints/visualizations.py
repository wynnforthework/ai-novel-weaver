"""
API endpoints for visualizations.
"""

import os
import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from ...core.visualization import (
    NovelVisualizer,
    VisualizationExportService,
    VisualizationSharingService,
    find_results_in_directory
)
from ...db.session import get_db
from ...models.novel import Novel
from ...schemas.visualization import (
    VisualizationRequest,
    VisualizationResponse,
    VisualizationExportRequest,
    VisualizationExportResponse,
    VisualizationShareRequest,
    VisualizationShareResponse,
    VisualizationPreview
)

router = APIRouter()
logger = logging.getLogger(__name__)

# Base directory for visualizations
VISUALIZATION_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "visualizations")
EXPORT_DIR = os.path.join(VISUALIZATION_DIR, "exports")
SHARE_DIR = os.path.join(VISUALIZATION_DIR, "shared")
SHARE_BASE_URL = "http://localhost:8000/api/v1/visualizations/shared"

# Ensure directories exist
os.makedirs(VISUALIZATION_DIR, exist_ok=True)
os.makedirs(EXPORT_DIR, exist_ok=True)
os.makedirs(SHARE_DIR, exist_ok=True)


@router.post("/{novel_id}/{visualization_type}", response_model=VisualizationResponse)
async def generate_visualization(
    novel_id: int,
    visualization_type: str,
    request: VisualizationRequest,
    db=Depends(get_db)
):
    """
    Generate a visualization for a novel.
    """
    try:
        # Get the novel
        novel = db.query(Novel).filter(Novel.id == novel_id).first()
        if not novel:
            raise HTTPException(status_code=404, detail="Novel not found")
        
        # Create visualizer
        visualizer = NovelVisualizer(novel_id, config={'output_base_dir': VISUALIZATION_DIR})
        
        # Generate visualization
        result = visualizer.generate(visualization_type, options=request.options)
        
        # Return response
        return VisualizationResponse(
            url=f"/api/v1/visualizations/files{result.url}",
            title=result.title,
            description=result.description,
            type=visualization_type,
            format=result.format
        )
    except Exception as e:
        logger.error(f"Error generating visualization: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{novel_id}/{visualization_type}/export", response_model=VisualizationExportResponse)
async def export_visualization(
    novel_id: int,
    visualization_type: str,
    request: VisualizationExportRequest,
    db=Depends(get_db)
):
    """
    Export a visualization to a specific format.
    """
    try:
        # Get the novel
        novel = db.query(Novel).filter(Novel.id == novel_id).first()
        if not novel:
            raise HTTPException(status_code=404, detail="Novel not found")
        
        # Create visualizer and export service
        visualizer = NovelVisualizer(novel_id, config={'output_base_dir': VISUALIZATION_DIR})
        export_service = VisualizationExportService(EXPORT_DIR)
        
        # Generate visualization
        result = visualizer.generate(visualization_type, options=request.options)
        
        # Export visualization
        if request.format == "png":
            exported_path = export_service.export_to_png(result)
        elif request.format == "pdf":
            exported_path = export_service.export_to_pdf(result)
        elif request.format == "svg":
            exported_path = export_service.export_to_svg(result)
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported format: {request.format}")
        
        # Return response
        return VisualizationExportResponse(
            url=f"/api/v1/visualizations/exports/{os.path.basename(exported_path)}",
            format=request.format,
            title=result.title
        )
    except Exception as e:
        logger.error(f"Error exporting visualization: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{novel_id}/{visualization_type}/share", response_model=VisualizationShareResponse)
async def share_visualization(
    novel_id: int,
    visualization_type: str,
    request: VisualizationShareRequest,
    db=Depends(get_db)
):
    """
    Share a visualization.
    """
    try:
        # Get the novel
        novel = db.query(Novel).filter(Novel.id == novel_id).first()
        if not novel:
            raise HTTPException(status_code=404, detail="Novel not found")
        
        # Create visualizer and sharing service
        visualizer = NovelVisualizer(novel_id, config={'output_base_dir': VISUALIZATION_DIR})
        sharing_service = VisualizationSharingService(SHARE_DIR, SHARE_BASE_URL)
        
        # Generate visualization
        result = visualizer.generate(visualization_type, options=request.options)
        
        # Generate share link
        share_url = sharing_service.generate_share_link(result)
        
        # Return response
        return VisualizationShareResponse(
            shareUrl=share_url,
            title=result.title,
            type=visualization_type
        )
    except Exception as e:
        logger.error(f"Error sharing visualization: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/recent", response_model=List[VisualizationPreview])
async def get_recent_visualizations(
    limit: int = Query(10, ge=1, le=50),
    novel_id: Optional[int] = None,
    visualization_type: Optional[str] = None,
    db=Depends(get_db)
):
    """
    Get recent visualizations.
    """
    try:
        # Find visualization results in the directory
        results = find_results_in_directory(
            VISUALIZATION_DIR,
            visualization_type=visualization_type
        )
        
        # Filter by novel ID if provided
        if novel_id is not None:
            results = [r for r in results if r.metadata.get('novel_id') == novel_id]
        
        # Sort by creation time (newest first)
        results.sort(key=lambda r: r.creation_time, reverse=True)
        
        # Limit the number of results
        results = results[:limit]
        
        # Convert to preview objects
        previews = []
        for result in results:
            # Get novel title
            novel_id_from_result = result.metadata.get('novel_id')
            novel_title = "Unknown"
            if novel_id_from_result:
                novel = db.query(Novel).filter(Novel.id == novel_id_from_result).first()
                if novel:
                    novel_title = novel.title
            
            previews.append(VisualizationPreview(
                id=os.path.basename(result.file_path),
                title=result.title or "Untitled",
                imageUrl=f"/api/v1/visualizations/files{result.url}" if result.format in ['png', 'jpg', 'jpeg', 'svg'] else None,
                novelId=novel_id_from_result,
                novelTitle=novel_title,
                type=result.visualization_type,
                createdAt=result.creation_time.isoformat()
            ))
        
        return previews
    except Exception as e:
        logger.error(f"Error getting recent visualizations: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/files/{path:path}")
async def get_visualization_file(path: str):
    """
    Get a visualization file.
    """
    try:
        from fastapi.responses import FileResponse
        import mimetypes
        import glob
        
        # First try the direct path
        file_path = os.path.join(VISUALIZATION_DIR, path)
        
        # If file doesn't exist, try to find it in the app/visualizations directory
        if not os.path.exists(file_path):
            # Extract the filename from the path
            filename = os.path.basename(path)
            
            # If path contains a timestamp directory, extract it
            path_parts = path.split('/')
            timestamp_dir = None
            for part in path_parts:
                if part.startswith('20') and len(part) == 15:  # Format: 20YYMMDD_HHMMSS
                    timestamp_dir = part
                    break
            
            # Search for the file in all novel directories
            if timestamp_dir:
                # Search in specific timestamp directory if provided
                search_pattern = os.path.join(VISUALIZATION_DIR, "novel_*", timestamp_dir, filename)
                matching_files = glob.glob(search_pattern)
                
                if not matching_files:
                    # Try app/visualizations directory
                    app_viz_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "app", "visualizations")
                    search_pattern = os.path.join(app_viz_dir, "novel_*", timestamp_dir, filename)
                    matching_files = glob.glob(search_pattern)
            else:
                # Search in all directories
                search_pattern = os.path.join(VISUALIZATION_DIR, "**", filename)
                matching_files = glob.glob(search_pattern, recursive=True)
                
                if not matching_files:
                    # Try app/visualizations directory
                    app_viz_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "app", "visualizations")
                    search_pattern = os.path.join(app_viz_dir, "**", filename)
                    matching_files = glob.glob(search_pattern, recursive=True)
            
            if matching_files:
                file_path = matching_files[0]
            else:
                raise HTTPException(status_code=404, detail="File not found")
        
        # Get the MIME type
        mime_type, _ = mimetypes.guess_type(file_path)
        if mime_type is None:
            mime_type = 'application/octet-stream'
        
        # Return the file
        return FileResponse(
            path=file_path,
            media_type=mime_type,
            filename=os.path.basename(file_path)
        )
    except Exception as e:
        logger.error(f"Error getting visualization file: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/exports/{path:path}")
async def get_export_file(path: str):
    """
    Get an exported visualization file.
    """
    try:
        from fastapi.responses import FileResponse
        import mimetypes
        
        file_path = os.path.join(EXPORT_DIR, path)
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found")
        
        
        # If file doesn't exist, try to find it in the app/visualizations directory
        if not os.path.exists(file_path):
            # Extract the filename from the path
            filename = os.path.basename(path)
            
            # If path contains a timestamp directory, extract it
            path_parts = path.split('/')
            timestamp_dir = None
            for part in path_parts:
                if part.startswith('20') and len(part) == 15:  # Format: 20YYMMDD_HHMMSS
                    timestamp_dir = part
                    break
            
            # Search for the file in all novel directories
            if timestamp_dir:
                # Search in specific timestamp directory if provided
                search_pattern = os.path.join(EXPORT_DIR, "novel_*", timestamp_dir, filename)
                matching_files = glob.glob(search_pattern)
                
                if not matching_files:
                    # Try app/visualizations directory
                    app_viz_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "app", "visualizations")
                    search_pattern = os.path.join(app_viz_dir, "novel_*", timestamp_dir, filename)
                    matching_files = glob.glob(search_pattern)
            else:
                # Search in all directories
                search_pattern = os.path.join(EXPORT_DIR, "**", filename)
                matching_files = glob.glob(search_pattern, recursive=True)
                
                if not matching_files:
                    # Try app/visualizations directory
                    app_viz_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "app", "visualizations")
                    search_pattern = os.path.join(app_viz_dir, "**", filename)
                    matching_files = glob.glob(search_pattern, recursive=True)
            
            if matching_files:
                file_path = matching_files[0]
            else:
                raise HTTPException(status_code=404, detail="File not found")
        
        # Get the MIME type
        mime_type, _ = mimetypes.guess_type(file_path)
        if mime_type is None:
            mime_type = 'application/octet-stream'
        
        # Return the file
        return FileResponse(
            path=file_path,
            media_type=mime_type,
            filename=os.path.basename(file_path)
        )
    except Exception as e:
        logger.error(f"Error getting export file: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/shared/{path:path}")
async def get_shared_file(path: str):
    """
    Get a shared visualization file.
    """
    try:
        from fastapi.responses import FileResponse
        import mimetypes
        
        file_path = os.path.join(SHARE_DIR, path)
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found")
        
        
        # If file doesn't exist, try to find it in the app/visualizations directory
        if not os.path.exists(file_path):
            # Extract the filename from the path
            filename = os.path.basename(path)
            
            # If path contains a timestamp directory, extract it
            path_parts = path.split('/')
            timestamp_dir = None
            for part in path_parts:
                if part.startswith('20') and len(part) == 15:  # Format: 20YYMMDD_HHMMSS
                    timestamp_dir = part
                    break
            
            # Search for the file in all novel directories
            if timestamp_dir:
                # Search in specific timestamp directory if provided
                search_pattern = os.path.join(SHARE_DIR, "novel_*", timestamp_dir, filename)
                matching_files = glob.glob(search_pattern)
                
                if not matching_files:
                    # Try app/visualizations directory
                    app_viz_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "app", "visualizations")
                    search_pattern = os.path.join(app_viz_dir, "novel_*", timestamp_dir, filename)
                    matching_files = glob.glob(search_pattern)
            else:
                # Search in all directories
                search_pattern = os.path.join(SHARE_DIR, "**", filename)
                matching_files = glob.glob(search_pattern, recursive=True)
                
                if not matching_files:
                    # Try app/visualizations directory
                    app_viz_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "app", "visualizations")
                    search_pattern = os.path.join(app_viz_dir, "**", filename)
                    matching_files = glob.glob(search_pattern, recursive=True)
            
            if matching_files:
                file_path = matching_files[0]
            else:
                raise HTTPException(status_code=404, detail="File not found")
        

        # Get the MIME type
        mime_type, _ = mimetypes.guess_type(file_path)
        if mime_type is None:
            mime_type = 'application/octet-stream'
        
        # Return the file
        return FileResponse(
            path=file_path,
            media_type=mime_type,
            filename=os.path.basename(file_path)
        )
    except Exception as e:
        logger.error(f"Error getting shared file: {e}")
        raise HTTPException(status_code=500, detail=str(e))