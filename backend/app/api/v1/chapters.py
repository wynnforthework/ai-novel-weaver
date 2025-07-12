from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ... import schemas
from ...crud import chapter as chapter_crud
from ...db.session import SessionLocal

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/{chapter_id}", response_model=schemas.novel.Chapter)
def read_chapter(chapter_id: int, db: Session = Depends(get_db)):
    """
    Retrieve a single chapter by its ID.
    """
    db_chapter = chapter_crud.get_chapter(db, chapter_id=chapter_id)
    if db_chapter is None:
        raise HTTPException(status_code=404, detail="Chapter not found")
    return db_chapter

@router.delete("/{chapter_id}", response_model=schemas.novel.Chapter)
def delete_chapter(chapter_id: int, db: Session = Depends(get_db)):
    """
    Delete a chapter by its ID.
    """
    db_chapter = chapter_crud.get_chapter(db, chapter_id=chapter_id)
    if db_chapter is None:
        raise HTTPException(status_code=404, detail="Chapter not found")
    return chapter_crud.delete_chapter(db=db, chapter_id=chapter_id) 