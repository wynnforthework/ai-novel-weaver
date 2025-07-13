from sqlalchemy.orm import Session, joinedload
from ..db.models import novel as models

def get_arc(db: Session, arc_id: int):
    """
    Retrieves a single arc by its ID, with its volume and novel pre-loaded.
    """
    return (
        db.query(models.Arc)
        .options(joinedload(models.Arc.volume).joinedload(models.Volume.novel))
        .filter(models.Arc.id == arc_id)
        .first()
    ) 