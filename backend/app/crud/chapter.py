from sqlalchemy.orm import Session
from typing import Optional
from ..db.models import novel as models

def get_chapter(db: Session, chapter_id: int):
    return db.query(models.Chapter).filter(models.Chapter.id == chapter_id).first()

def create_chapter(db: Session, title: str, summary: str, content: str, order: int, arc_id: int):
    """
    创建新章节
    """
    db_chapter = models.Chapter(
        title=title,
        summary=summary,
        content=content,
        order=order,
        arc_id=arc_id
    )
    db.add(db_chapter)
    db.commit()
    db.refresh(db_chapter)
    return db_chapter

def update_chapter(db: Session, chapter_id: int, title: str, summary: str, content: Optional[str] = None):
    db_chapter = get_chapter(db, chapter_id)
    if db_chapter:
        db_chapter.title = title  # type: ignore
        db_chapter.summary = summary  # type: ignore
        if content is not None:
            db_chapter.content = content  # type: ignore
        db.add(db_chapter)
        db.commit()
        db.refresh(db_chapter)
    return db_chapter

def delete_chapter(db: Session, chapter_id: int):
    db_chapter = get_chapter(db, chapter_id)
    if db_chapter:
        db.delete(db_chapter)
        db.commit()
    return db_chapter 