from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from ...crud import database as database_crud
from ...db.session import SessionLocal

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/clear", status_code=status.HTTP_204_NO_CONTENT)
def clear_all_data(db: Session = Depends(get_db)):
    """
    Deletes all data from the database.
    """
    database_crud.clear_database(db)
    return 