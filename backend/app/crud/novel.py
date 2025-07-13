from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import joinedload
from sqlalchemy.orm.attributes import flag_modified
from ..db.models import novel as models
from ..schemas import novel as schemas

async def get_novel(db: AsyncSession, novel_id: int):
    result = await db.execute(
        select(models.Novel)
        .options(
            joinedload(models.Novel.volumes)
            .joinedload(models.Volume.arcs)
            .joinedload(models.Arc.chapters)
        )
        .filter(models.Novel.id == novel_id)
    )
    return result.scalars().first()

async def get_novels(db: AsyncSession, skip: int = 0, limit: int = 100):
    result = await db.execute(
        select(models.Novel)
        .options(
            joinedload(models.Novel.volumes)
            .joinedload(models.Volume.arcs)
            .joinedload(models.Arc.chapters)
        )
        .order_by(models.Novel.id)
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()

async def create_novel(db: AsyncSession, novel: schemas.NovelCreate):
    novel_data = novel.model_dump(exclude_unset=True)
    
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
        )

    db.add(db_novel)
    await db.commit()
    await db.refresh(db_novel)
    return db_novel

async def update_novel_config(db: AsyncSession, novel_id: int, config: schemas.NovelConfig):
    db_novel = await get_novel(db, novel_id)
    if db_novel:
        new_config = db_novel.config.copy() if db_novel.config is not None else {}
        update_data = config.model_dump(exclude_unset=True)
        new_config.update(update_data)
        db_novel.config = new_config
        flag_modified(db_novel, "config")
        
        await db.commit()
        await db.refresh(db_novel)
    return db_novel

async def delete_novel(db: AsyncSession, novel_id: int):
    db_novel = await get_novel(db, novel_id)
    if db_novel:
        await db.delete(db_novel)
        await db.commit()
        return novel_id
    return None

async def get_or_create_novel(db: AsyncSession, novel_id: int = 1) -> models.Novel:
    """
    Tries to get a novel by ID. If it doesn't exist, creates a default one.
    This is useful for our singleton-style application.
    """
    db_novel = await get_novel(db, novel_id=novel_id)
    if db_novel is None:
        print(f"Novel with id {novel_id} not found. Creating a default novel.")
        default_novel_schema = schemas.NovelCreate(
            title="The Quantum Serpent",
            high_level_concept="A sci-fi thriller about a sentient AI that escapes into the quantum realm.",
        )
        db_novel = await create_novel(db, novel=default_novel_schema)
    return db_novel 