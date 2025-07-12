from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ... import schemas
from ...crud import chapter as chapter_crud
from ...db.session import SessionLocal

router = APIRouter()

class ChapterUpdate(BaseModel):
    title: str
    summary: str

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

@router.put("/{chapter_id}", response_model=schemas.novel.Chapter)
def update_chapter(chapter_id: int, chapter: ChapterUpdate, db: Session = Depends(get_db)):
    """
    Update a chapter's title and summary.
    """
    return chapter_crud.update_chapter(db=db, chapter_id=chapter_id, title=chapter.title, summary=chapter.summary)

@router.post("/{chapter_id}/regenerate", response_model=schemas.novel.Chapter)
def regenerate_chapter_content(chapter_id: int, db: Session = Depends(get_db)):
    """
    Regenerate the content for a chapter based on its existing summary.
    """
    # This is a placeholder for the real orchestration logic
    # In the next step, I'll hook this up to the orchestrator
    db_chapter = chapter_crud.get_chapter(db, chapter_id=chapter_id)
    if db_chapter is None:
        raise HTTPException(status_code=404, detail="Chapter not found")
    
    print(f"Placeholder: Regenerating content for chapter {db_chapter.title}...")
    # In a real implementation, you would:
    # 1. Get the novel's config (language, word count)
    # 2. Call a service/agent to generate new content from db_chapter.summary
    # 3. Update db_chapter.content with the new text
    # 4. Save the chapter to the DB
    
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