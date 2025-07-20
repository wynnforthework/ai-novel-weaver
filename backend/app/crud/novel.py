from sqlalchemy.orm import Session, joinedload
from sqlalchemy.orm.attributes import flag_modified
from ..db.models import novel as models
from ..schemas import novel as schemas

def get_novel(db: Session, novel_id: int):
    return db.query(models.Novel).options(
        joinedload(models.Novel.volumes)
        .joinedload(models.Volume.arcs)
        .joinedload(models.Arc.chapters)
    ).filter(models.Novel.id == novel_id).first()

def get_novels(db: Session, skip: int = 0, limit: int = 100):
    try:
        # First, get all novels
        novels = db.query(models.Novel).order_by(models.Novel.id).offset(skip).limit(limit).all()
        
        # For each novel, manually load volumes, arcs, and chapters
        for novel in novels:
            # Load volumes
            novel.volumes = db.query(models.Volume).filter(models.Volume.novel_id == novel.id).all()
            for volume in novel.volumes:
                # Load arcs for each volume
                volume.arcs = db.query(models.Arc).filter(models.Arc.volume_id == volume.id).all()
                for arc in volume.arcs:
                    # Load chapters for each arc
                    arc.chapters = db.query(models.Chapter).filter(models.Chapter.arc_id == arc.id).all()
        
        return novels
    except Exception as e:
        print(f"Error in get_novels: {e}")
        import traceback
        traceback.print_exc()
        raise

def create_novel(db: Session, novel: schemas.NovelCreate):
    novel_data = novel.model_dump(exclude_unset=True)
    
    # 使用集中化配置管理器的默认配置
    from ..core.config_manager import get_default_novel_config
    default_config = get_default_novel_config()
    
    # 合并提供的配置和默认配置
    final_config = {**default_config, **novel_data.get('config', {})}
    
    # Create instance without the JSON field
    db_novel = models.Novel(
        title=novel.title,
        high_level_concept=novel.high_level_concept
    )

    # Use setattr to bypass strict type checking for the JSON field
    setattr(db_novel, 'config', final_config)

    db.add(db_novel)
    # We flush to get the ID for the new novel, but we don't commit yet.
    # The transaction will be committed by the API endpoint.
    db.flush()
    db.refresh(db_novel)
    return db_novel

def update_novel_config(db: Session, novel_id: int, config: schemas.NovelConfig):
    db_novel = get_novel(db, novel_id)
    if db_novel:
        new_config = db_novel.config.copy() if db_novel.config is not None else {}
        update_data = config.model_dump(exclude_unset=True)
        new_config.update(update_data)
        
        # Use setattr for safer assignment to the JSON field
        setattr(db_novel, 'config', new_config)
        flag_modified(db_novel, "config")
        
        db.commit()
        db.refresh(db_novel)
    return db_novel

def delete_novel(db: Session, novel_id: int):
    db_novel = get_novel(db, novel_id)
    if db_novel:
        db.delete(db_novel)
        db.commit()
        return novel_id
    return None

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
        )
        db_novel = create_novel(db, novel=default_novel_schema)
    return db_novel

def create_volume(db: Session, novel_id: int, title: str) -> models.Volume:
    """创建卷"""
    db_volume = models.Volume(
        novel_id=novel_id,
        title=title
    )
    db.add(db_volume)
    db.commit()
    db.refresh(db_volume)
    return db_volume

def create_arc(db: Session, volume_id: int, title: str) -> models.Arc:
    """创建情节弧线"""
    db_arc = models.Arc(
        volume_id=volume_id,
        title=title
    )
    db.add(db_arc)
    db.commit()
    db.refresh(db_arc)
    return db_arc

def create_chapter(db: Session, arc_id: int, title: str, summary: str) -> models.Chapter:
    """创建章节"""
    db_chapter = models.Chapter(
        arc_id=arc_id,
        title=title,
        summary=summary
    )
    db.add(db_chapter)
    db.commit()
    db.refresh(db_chapter)
    return db_chapter 