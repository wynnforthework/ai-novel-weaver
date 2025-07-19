from sqlalchemy.orm import Session
from .. import crud
from ..models.novel import Novel as NovelORM, Volume, Arc

def kickstart_novel(db: Session, novel: NovelORM) -> NovelORM:
    """
    简化版本的小说启动函数
    创建基本的卷和弧线结构
    """
    print(f"Kickstarting novel '{novel.title}' (ID: {novel.id})...")
    
    try:
        # 如果没有卷，创建第一卷
        if not novel.volumes:
            volume = Volume(
                novel_id=novel.id,
                title="第一卷",
                blueprint="故事的开始",
                order=1
            )
            db.add(volume)
            db.flush()  # 获取volume的ID
            
            # 为第一卷创建第一个弧线
            arc = Arc(
                volume_id=volume.id,
                title="序章",
                summary="故事的开端",
                order=1
            )
            db.add(arc)
            db.flush()
        
        print(f"Kickstart for novel '{novel.title}' complete.")
        return novel
        
    except Exception as e:
        print(f"Error in kickstart_novel: {e}")
        raise 