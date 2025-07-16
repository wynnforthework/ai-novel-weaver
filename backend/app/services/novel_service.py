from sqlalchemy.orm import Session
from .. import crud
from ..services.orchestrator import Orchestrator
from ..services.llm_service import LLMService
from ..db.models.novel import Novel as NovelORM, Volume, Arc

class NovelService:
    """小说服务类"""
    
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service
    
    async def create_volume(self, db: Session, novel_id: int, title: str, concept: str) -> Volume:
        """创建新卷"""
        # 获取当前卷数，用于设置order
        novel = db.query(NovelORM).filter(NovelORM.id == novel_id).first()
        if not novel:
            raise ValueError(f"Novel with id {novel_id} not found")
        
        order = len(novel.volumes) + 1
        
        volume = Volume(
            title=title,
            summary=concept,
            blueprint="",
            order=order,
            novel_id=novel_id
        )
        
        db.add(volume)
        db.commit()
        db.refresh(volume)
        
        return volume
    
    async def create_arc(self, db: Session, volume_id: int, title: str, concept: str) -> Arc:
        """创建新情节段"""
        # 获取当前情节段数，用于设置order
        volume = db.query(Volume).filter(Volume.id == volume_id).first()
        if not volume:
            raise ValueError(f"Volume with id {volume_id} not found")
        
        order = len(volume.arcs) + 1
        
        arc = Arc(
            title=title,
            summary=concept,
            order=order,
            volume_id=volume_id
        )
        
        db.add(arc)
        db.commit()
        db.refresh(arc)
        
        return arc

def kickstart_novel(db: Session, novel: NovelORM) -> NovelORM:
    """
    This is a synchronous, potentially long-running service.
    It takes an existing novel ORM object and populates it with initial content.
    The caller is responsible for committing the transaction.
    """
    print(f"Kickstarting novel '{novel.title}' (ID: {novel.id})...")
    
    # The LLM Service is synchronous
    llm_service = LLMService()
    orchestrator = Orchestrator(novel=novel, llm_service=llm_service)
    
    # The orchestrator will modify the 'novel' object in-place by adding
    # volumes and arcs to its relationships.
    if not novel.volumes:
        orchestrator.generate_new_volume()
    
    # This check assumes generate_new_volume was successful
    if novel.volumes and not novel.volumes[0].arcs:
        orchestrator.generate_new_arc()

    # The 'novel' object is now dirty with new volumes and arcs.
    # The calling function will handle the commit.
    print(f"Kickstart for novel '{novel.title}' complete. Changes are ready to be committed.")
    return novel 