from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ... import schemas
from ...crud import novel as novel_crud
from ...db.session import SessionLocal

router = APIRouter()

# Dependency for getting a DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/", response_model=List[schemas.novel.Novel])
def read_novels(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Retrieve all novels.
    """
    novels = novel_crud.get_novels(db, skip=skip, limit=limit)
    return novels

@router.post("/", response_model=schemas.novel.Novel)
def create_novel(novel: schemas.novel.NovelCreate, db: Session = Depends(get_db)):
    """
    Create a new novel.
    """
    return novel_crud.create_novel(db=db, novel=novel)

@router.get("/{novel_id}", response_model=schemas.novel.Novel)
def read_novel(novel_id: int, db: Session = Depends(get_db)):
    """
    Retrieve a single novel by its ID.
    """
    db_novel = novel_crud.get_novel(db, novel_id=novel_id)
    if db_novel is None:
        raise HTTPException(status_code=404, detail="Novel not found")
    return db_novel

@router.put("/{novel_id}/config", response_model=schemas.novel.Novel)
def update_novel_config(novel_id: int, config: schemas.novel.NovelConfig, db: Session = Depends(get_db)):
    """
    Update the configuration for a specific novel.
    """
    db_novel = novel_crud.update_novel_config(db=db, novel_id=novel_id, config=config)
    if db_novel is None:
        raise HTTPException(status_code=404, detail="Novel not found")
    return db_novel

@router.delete("/{novel_id}", response_model=schemas.novel.Novel)
def delete_novel(novel_id: int, db: Session = Depends(get_db)):
    """
    Delete a novel by its ID.
    """
    db_novel = novel_crud.get_novel(db, novel_id=novel_id)
    if db_novel is None:
        raise HTTPException(status_code=404, detail="Novel not found")
    return novel_crud.delete_novel(db=db, novel_id=novel_id) 