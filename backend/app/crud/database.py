from sqlalchemy.orm import Session
from ..db.session import Base

def clear_database(db: Session) -> None:
    """
    Deletes all data from all tables.
    """
    # We iterate in reverse to handle foreign key constraints
    for table in reversed(Base.metadata.sorted_tables):
        db.execute(table.delete())
    db.commit() 