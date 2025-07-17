"""
Schemas for visualization API.
"""

from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class VisualizationRequest(BaseModel):
    """Request for generating a visualization."""
    options: Dict[str, Any] = Field(default_factory=dict)


class VisualizationResponse(BaseModel):
    """Response for a generated visualization."""
    url: str
    title: str
    description: Optional[str] = None
    type: str
    format: str


class VisualizationExportRequest(BaseModel):
    """Request for exporting a visualization."""
    format: str
    options: Dict[str, Any] = Field(default_factory=dict)


class VisualizationExportResponse(BaseModel):
    """Response for an exported visualization."""
    url: str
    format: str
    title: str


class VisualizationShareRequest(BaseModel):
    """Request for sharing a visualization."""
    options: Dict[str, Any] = Field(default_factory=dict)


class VisualizationShareResponse(BaseModel):
    """Response for a shared visualization."""
    shareUrl: str
    title: str
    type: str


class VisualizationPreview(BaseModel):
    """Preview of a visualization for the dashboard."""
    id: str
    title: str
    imageUrl: Optional[str] = None
    novelId: Optional[int] = None
    novelTitle: str
    type: str
    createdAt: str