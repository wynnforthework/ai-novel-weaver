from pydantic import BaseModel, Field
from typing import List, Optional, Any, Dict

# --- Config Schema ---
class NovelConfig(BaseModel):
    language: str = "Chinese"
    word_count_min: int = 1000
    word_count_max: int = 10000

# --- Base Schemas ---
# These are the base schemas with fields common to both creation and reading.

class ChapterBase(BaseModel):
    title: str
    summary: str
    content: str
    version: int = 1

class ChapterUpdate(BaseModel):
    title: str
    summary: str
    content: Optional[str] = None

class ChapterCreateConfig(BaseModel):
    title: Optional[str] = None
    summary: Optional[str] = None # This is the chapter outline/大纲
    word_count_min: Optional[int] = None
    word_count_max: Optional[int] = None

class ChapterBulkCreateConfig(ChapterCreateConfig):
    count: int = 1

class ChapterRegenerateConfig(BaseModel):
    title: Optional[str] = None
    summary: Optional[str] = None
    word_count_min: Optional[int] = None
    word_count_max: Optional[int] = None

class ArcBase(BaseModel):
    title: str
    summary: str

class VolumeBase(BaseModel):
    title: str
    summary: Optional[str] = None
    blueprint: Optional[str] = None

class NovelBase(BaseModel):
    title: str
    high_level_concept: str
    config: NovelConfig = Field(default_factory=NovelConfig)


# --- Create Schemas ---
# These schemas are used when creating new objects. They don't include IDs or relationships.

class ChapterCreate(ChapterBase):
    pass

class ArcCreate(ArcBase):
    pass

class VolumeCreate(VolumeBase):
    pass

class NovelCreate(NovelBase):
    pass


# --- Read Schemas (for API responses) ---
# These schemas include the ID and nested objects for reading data.
# The 'from_attributes = True' allows Pydantic to read data from ORM models.

class Chapter(ChapterBase):
    id: int
    class Config:
        from_attributes = True

class Arc(ArcBase):
    id: int
    chapters: List[Chapter] = []
    class Config:
        from_attributes = True

class Volume(VolumeBase):
    id: int
    arcs: List[Arc] = []
    class Config:
        from_attributes = True

class Novel(NovelBase):
    id: int
    volumes: List[Volume] = []
    class Config:
        from_attributes = True

class NovelDeleteResponse(BaseModel):
    message: str
    novel_id: int 

class IdeaExpansionRequest(BaseModel):
    idea: str
    genre: Optional[str] = None
    style: Optional[str] = None