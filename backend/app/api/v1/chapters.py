from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from sqlalchemy.orm import Session

from ...db.session import SessionLocal
from ...schemas.novel import Chapter, ChapterUpdate, ChapterCreateConfig, ChapterRegenerateConfig, ChapterBulkCreateConfig
from ...crud import chapter as chapter_crud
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
    new_chapter = chapter_service.create_new_chapter(db=db, arc_id=arc_id, config=config)
    if not new_chapter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Arc with id {arc_id} not found or failed to generate chapter."
        )
    return new_chapter

@router.post("/arcs/{arc_id}/chapters/outline", response_model=Chapter, status_code=status.HTTP_201_CREATED)
def create_chapter_outline(arc_id: int, config: ChapterCreateConfig, db: Session = Depends(get_db)):
    """
    创建章节大纲（只有标题和摘要，没有正文）
    """
    try:
        new_chapter = chapter_service.create_chapter_outline(db=db, arc_id=arc_id, config=config)
        if not new_chapter:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Arc with id {arc_id} not found or failed to generate chapter outline."
            )
        return new_chapter
    except ValueError as e:
        # 处理服务层抛出的ValueError（如arc不存在）
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        # 处理其他异常
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create chapter outline: {str(e)}"
        )

@router.post("/{chapter_id}/content", response_model=Chapter)
def create_chapter_content(chapter_id: int, config: ChapterCreateConfig, db: Session = Depends(get_db)):
    """
    为已有章纲的章节创建正文内容
    """
    updated_chapter = chapter_service.create_chapter_content(db=db, chapter_id=chapter_id, config=config)
    if not updated_chapter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chapter with id {chapter_id} not found or failed to generate content."
        )
    return updated_chapter

@router.post("/arcs/{arc_id}/bulk-create-chapters", response_model=List[Chapter])
def create_chapters_in_bulk(arc_id: int, config: ChapterBulkCreateConfig, db: Session = Depends(get_db)):
    try:
        new_chapters = chapter_service.bulk_create_chapters(db=db, arc_id=arc_id, config=config)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    return new_chapters

@router.get("/{chapter_id}", response_model=Chapter)
def read_chapter(chapter_id: int, db: Session = Depends(get_db)):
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
def regenerate_chapter(chapter_id: int, config: ChapterRegenerateConfig, db: Session = Depends(get_db)):
    regenerated_chapter = chapter_service.regenerate_chapter_content(db=db, chapter_id=chapter_id, config=config)
    if not regenerated_chapter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chapter with id {chapter_id} not found or failed to regenerate."
        )
    return regenerated_chapter


@router.delete("/{chapter_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_chapter(chapter_id: int, db: Session = Depends(get_db)):
    success = chapter_crud.delete_chapter(db=db, chapter_id=chapter_id)
    if not success:
        raise HTTPException(status_code=404, detail="Chapter not found")
    return 