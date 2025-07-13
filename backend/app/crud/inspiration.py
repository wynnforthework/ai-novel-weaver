from sqlalchemy.orm import Session
from ..db.models.inspiration import Inspiration as InspirationModel
from ..schemas.inspiration import InspirationCreate

def create_inspiration(db: Session, inspiration: InspirationCreate) -> InspirationModel:
    """
    Creates a new inspiration record in the database.
    """
    db_inspiration = InspirationModel(**inspiration.model_dump())
    db.add(db_inspiration)
    db.commit()
    db.refresh(db_inspiration)
    return db_inspiration

def get_inspirations(db: Session, skip: int = 0, limit: int = 100) -> list[InspirationModel]:
    """
    Retrieves all inspiration records from the database.
    """
    return db.query(InspirationModel).offset(skip).limit(limit).all()

def get_inspiration(db: Session, inspiration_id: int) -> InspirationModel | None:
    """
    Retrieves a single inspiration by its ID.
    """
    return db.query(InspirationModel).filter(InspirationModel.id == inspiration_id).first() 