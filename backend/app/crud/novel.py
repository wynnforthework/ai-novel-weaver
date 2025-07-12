from sqlalchemy.orm import Session, joinedload
from ..db.models import novel as models
from ..schemas import novel as schemas

def get_novel(db: Session, novel_id: int):
    return (
        db.query(models.Novel)
        .options(
            joinedload(models.Novel.volumes)
            .joinedload(models.Volume.arcs)
            .joinedload(models.Arc.chapters)
        )
        .filter(models.Novel.id == novel_id)
        .first()
    )

def get_novels(db: Session, skip: int = 0, limit: int = 100):
    return (
        db.query(models.Novel)
        .options(
            joinedload(models.Novel.volumes)
            .joinedload(models.Volume.arcs)
            .joinedload(models.Arc.chapters)
        )
        .order_by(models.Novel.id)
        .offset(skip)
        .limit(limit)
        .all()
    )

def create_novel(db: Session, novel: schemas.NovelCreate):
    # Use the Pydantic model's dump to get a dictionary
    novel_data = novel.model_dump(exclude_unset=True)
    
    # Let the database default handle the config if it's not provided
    if 'config' in novel_data:
        db_novel = models.Novel(
            title=novel.title,
            high_level_concept=novel.high_level_concept,
            config=novel_data['config']
        )
    else:
        db_novel = models.Novel(
            title=novel.title,
            high_level_concept=novel.high_level_concept
            # config is omitted, so DB default will be used
        )

    db.add(db_novel)
    db.commit()
    db.refresh(db_novel)
    return db_novel

def get_or_create_novel(db: Session, novel_id: int = 1) -> models.Novel:
    """
    Tries to get a novel by ID. If it doesn't exist, creates a default one.
    This is useful for our singleton-style application.
    """
    db_novel = get_novel(db, novel_id=novel_id)
    if db_novel is None:
        print(f"Novel with id {novel_id} not found. Creating a default novel.")
        default_novel_schema = schemas.NovelCreate(
            title="The Quantum Serpent",
            high_level_concept="A sci-fi thriller about a sentient AI that escapes into the quantum realm.",
            # config will use default from the model
        )
        db_novel = create_novel(db, novel=default_novel_schema)
    return db_novel

def update_novel(db: Session, novel: models.Novel):
    """
    Takes a novel ORM object that has been modified in memory and commits the changes.
    """
    db.add(novel)
    db.commit()
    db.refresh(novel)
    return novel

def update_novel_config(db: Session, novel_id: int, config: schemas.NovelConfig) -> models.Novel:
    """
    Updates the configuration for a specific novel.
    """
    db_novel = get_novel(db, novel_id=novel_id)
    if db_novel:
        db_novel.config = config.model_dump()
        db.add(db_novel)
        db.commit()
        db.refresh(db_novel)
    return db_novel

def delete_novel(db: Session, novel_id: int):
    """
    Deletes a novel and all of its associated data (volumes, arcs, chapters).
    """
    db_novel = get_novel(db, novel_id=novel_id)
    if db_novel:
        db.delete(db_novel)
        db.commit()
    return db_novel 