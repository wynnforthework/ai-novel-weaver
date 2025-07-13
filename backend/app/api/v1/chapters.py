from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy.orm import Session

from ...schemas.novel import Chapter, ChapterUpdate, ChapterCreateConfig, ChapterRegenerateConfig, ChapterBulkCreateConfig
from ...crud import chapter as chapter_crud
from ...db.session import SessionLocal
from ...services import chapter_service

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/arcs/{arc_id}/chapters", response_model=Chapter, status_code=status.HTTP_201_CREATED)
def create_new_chapter_for_arc(arc_id: int, config: ChapterCreateConfig, db: Session = Depends(get_db)):
    """
    Generates and adds a new chapter for a specific arc.
    """
    new_chapter = chapter_service.generate_and_add_chapter(db=db, arc_id=arc_id, config=config)
    if not new_chapter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Arc with id {arc_id} not found or failed to generate chapter."
        )
    return new_chapter

@router.post("/arcs/{arc_id}/bulk-create-chapters", response_model=List[Chapter])
def create_chapters_in_bulk(arc_id: int, config: ChapterBulkCreateConfig, db: Session = Depends(get_db)):
    """
    Creates multiple chapters in a row for a given arc.
    """
    try:
        new_chapters = chapter_service.bulk_create_chapters(
            db=db, arc_id=arc_id, config=config
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    if not new_chapters:
        raise HTTPException(status_code=400, detail="Failed to create chapters in bulk.")
    return new_chapters

@router.get("/{chapter_id}", response_model=Chapter)
def read_chapter(chapter_id: int, db: Session = Depends(get_db)):
    """
    Retrieve a single chapter by its ID.
    """
    db_chapter = chapter_crud.get_chapter(db, chapter_id=chapter_id)
    if db_chapter is None:
        raise HTTPException(status_code=404, detail="Chapter not found")
    return db_chapter

@router.put("/{chapter_id}", response_model=Chapter)
def update_chapter(chapter_id: int, chapter: ChapterUpdate, db: Session = Depends(get_db)):
    """
    Update a chapter's title, summary, and content.
    """
    return chapter_crud.update_chapter(
        db=db, 
        chapter_id=chapter_id, 
        title=chapter.title, 
        summary=chapter.summary,
        content=chapter.content
    )

@router.post("/{chapter_id}/regenerate", response_model=Chapter)
def regenerate_chapter_content(chapter_id: int, config: ChapterRegenerateConfig, db: Session = Depends(get_db)):
    """
    Regenerate the content for a chapter based on its existing summary,
    with optional overrides for title, summary, and word count.
    """
    regenerated_chapter = chapter_service.regenerate_chapter(
        db=db, 
        chapter_id=chapter_id,
        config=config
    )
    if not regenerated_chapter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chapter with id {chapter_id} not found or failed to regenerate."
        )
    return regenerated_chapter


@router.delete("/{chapter_id}", response_model=Chapter)
def delete_chapter(chapter_id: int, db: Session = Depends(get_db)):
    """
    Delete a chapter by its ID.
    """
    db_chapter = chapter_crud.get_chapter(db, chapter_id=chapter_id)
    if db_chapter is None:
        raise HTTPException(status_code=404, detail="Chapter not found")
    return chapter_crud.delete_chapter(db=db, chapter_id=chapter_id) 