from sqlalchemy.orm import Session
from ..db.models import novel as models

def get_chapter(db: Session, chapter_id: int):
    return db.query(models.Chapter).filter(models.Chapter.id == chapter_id).first()

def update_chapter(db: Session, chapter_id: int, title: str, summary: str) -> models.Chapter:
    """
    Updates a chapter's title and summary.
    """
    db_chapter = get_chapter(db, chapter_id=chapter_id)
    if db_chapter:
        db_chapter.title = title
        db_chapter.summary = summary
        db.add(db_chapter)
        db.commit()
        db.refresh(db_chapter)
    return db_chapter

def delete_chapter(db: Session, chapter_id: int):
    """
    Deletes a chapter by its ID.
    """
    db_chapter = get_chapter(db, chapter_id=chapter_id)
    if db_chapter:
        db.delete(db_chapter)
        db.commit()
    return db_chapter 