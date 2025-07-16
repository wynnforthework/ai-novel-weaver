from pydantic import BaseModel, Field
from typing import List, Optional, Any, Dict

# --- Config Schema ---
class NovelConfig(BaseModel):
    language: str = "Chinese"
    word_count_min: int = 1000
    target_word_count: int = 1000000
    chapters_per_arc: int = 10

class ChapterConfig(BaseModel):
    summary: str
    word_count_min: Optional[int] = None
    existing_title: Optional[str] = None
    language: Optional[str] = None

class ChapterCreateConfig(BaseModel):
    summary: str
    word_count_min: Optional[int] = None
    existing_title: Optional[str] = None
    language: Optional[str] = None

class ChapterUpdateConfig(BaseModel):
    summary: Optional[str] = None
    word_count_min: Optional[int] = None
    existing_title: Optional[str] = None
    language: Optional[str] = None

class ChapterRegenerateConfig(BaseModel):
    summary: Optional[str] = None
    word_count_min: Optional[int] = None
    existing_title: Optional[str] = None
    language: Optional[str] = None

class ChapterBulkCreateConfig(BaseModel):
    chapter_count: int
    base_summary: str
    word_count_min: Optional[int] = None
    language: Optional[str] = None

# --- Chapter Schema ---
class ChapterBase(BaseModel):
    title: str
    summary: str
    content: str
    order: int
    
    class Config:
        from_attributes = True

class ChapterCreate(ChapterBase):
    pass

class ChapterUpdate(BaseModel):
    title: Optional[str] = None
    summary: Optional[str] = None
    content: Optional[str] = None
    order: Optional[int] = None

class ChapterInDB(ChapterBase):
    id: int
    arc_id: int
    
    class Config:
        from_attributes = True

class Chapter(ChapterBase):
    id: int
    arc_id: int
    
    class Config:
        from_attributes = True

# --- Arc Schema ---
class ArcBase(BaseModel):
    title: str
    summary: str
    order: int
    
    class Config:
        from_attributes = True

class ArcCreate(ArcBase):
    pass

class ArcUpdate(BaseModel):
    title: Optional[str] = None
    summary: Optional[str] = None
    order: Optional[int] = None

class ArcInDB(ArcBase):
    id: int
    volume_id: int
    
    class Config:
        from_attributes = True

class Arc(ArcBase):
    id: int
    volume_id: int
    chapters: List[Chapter] = []
    
    class Config:
        from_attributes = True

# --- Volume Schema ---
class VolumeBase(BaseModel):
    title: str
    summary: str
    blueprint: str
    order: int
    
    class Config:
        from_attributes = True

class VolumeCreate(VolumeBase):
    pass

class VolumeUpdate(BaseModel):
    title: Optional[str] = None
    summary: Optional[str] = None
    blueprint: Optional[str] = None
    order: Optional[int] = None

class VolumeInDB(VolumeBase):
    id: int
    novel_id: int
    
    class Config:
        from_attributes = True

class Volume(VolumeBase):
    id: int
    novel_id: int
    arcs: List[Arc] = []
    
    class Config:
        from_attributes = True

# --- Novel Schema ---
class NovelBase(BaseModel):
    title: str
    high_level_concept: str
    config: NovelConfig = Field(default_factory=NovelConfig)

class NovelCreate(NovelBase):
    pass

class NovelUpdate(BaseModel):
    title: Optional[str] = None
    high_level_concept: Optional[str] = None
    config: Optional[NovelConfig] = None

class NovelInDB(NovelBase):
    id: int
    
    class Config:
        from_attributes = True

class Novel(NovelBase):
    id: int
    volumes: List[Volume] = []
    
    class Config:
        from_attributes = True

# --- NovelConfigUpdateRequest Schema ---
class NovelConfigUpdateRequest(BaseModel):
    target_word_count: int
    word_count_min: int
    language: str
    chapters_per_arc: int

class NovelDeleteResponse(BaseModel):
    message: str
    novel_id: int 