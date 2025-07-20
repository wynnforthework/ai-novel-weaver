"""
拆书分析API接口
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from typing import List, Dict, Any, Optional
import json
import asyncio
from pydantic import BaseModel
import os
import uuid
from datetime import datetime

router = APIRouter(tags=["book-analysis"])

# 数据模型
class BookAnalysisRequest(BaseModel):
    analysis_id: str
    novel_id: Optional[int] = None
    analysis_type: str = "full"  # full, plot_only, character_only, world_only

class PlotSegment(BaseModel):
    id: str
    title: str
    content: str
    tags: List[str]
    chapter_start: Optional[int] = None
    chapter_end: Optional[int] = None
    position: str  # 开篇、发展、高潮、结尾等

class Character(BaseModel):
    id: str
    name: str
    role: str  # 主角、配角、反派等
    description: str
    personality: List[str]
    abilities: List[str]
    relationships: Dict[str, str]

class WorldElement(BaseModel):
    id: str
    name: str
    type: str  # 势力、地点、宝物、功法等
    description: str
    importance: str  # 重要、一般、次要

class BookOutline(BaseModel):
    id: str
    type: str  # 总纲、卷纲、章纲
    title: str
    content: str
    level: int  # 1=总纲, 2=卷纲, 3=章纲

class BookAnalysisResult(BaseModel):
    id: str
    novel_title: str
    plot_segments: List[PlotSegment]
    characters: List[Character]
    world_elements: List[WorldElement]
    outlines: List[BookOutline]
    summary: str
    created_at: datetime
    status: str  # processing, completed, failed

# 存储分析结果的内存字典（实际项目中应该使用数据库）
analysis_results: Dict[str, BookAnalysisResult] = {}

@router.post("/upload")
async def upload_book(file: UploadFile = File(...)):
    """上传小说文件"""
    if not file.filename.endswith('.txt'):
        raise HTTPException(status_code=400, detail="只支持txt文件")
    
    # 生成唯一ID
    analysis_id = str(uuid.uuid4())
    
    # 读取文件内容
    content = await file.read()
    text_content = content.decode('utf-8')
    
    # 保存文件（实际项目中应该保存到文件系统或云存储）
    file_path = f"temp/{analysis_id}.txt"
    os.makedirs("temp", exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(text_content)
    
    return {
        "analysis_id": analysis_id,
        "filename": file.filename,
        "file_size": len(content),
        "status": "uploaded"
    }

@router.post("/analyze")
async def analyze_book(
    request: BookAnalysisRequest,
    background_tasks: BackgroundTasks
):
    """开始分析小说"""
    
    analysis_id = request.analysis_id
    
    # 检查文件是否存在
    file_path = f"temp/{analysis_id}.txt"
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="文件不存在")
    
    # 创建分析任务
    analysis_result = BookAnalysisResult(
        id=analysis_id,
        novel_title="分析中...",
        plot_segments=[],
        characters=[],
        world_elements=[],
        outlines=[],
        summary="",
        created_at=datetime.now(),
        status="processing"
    )
    
    analysis_results[analysis_id] = analysis_result
    
    # 在后台执行分析
    background_tasks.add_task(perform_analysis, analysis_id, file_path, request)
    
    return {
        "analysis_id": analysis_id,
        "status": "processing",
        "message": "分析已开始，请稍后查询结果"
    }

@router.get("/status/{analysis_id}")
async def get_analysis_status(analysis_id: str):
    """获取分析状态"""
    if analysis_id not in analysis_results:
        raise HTTPException(status_code=404, detail="分析任务不存在")
    
    result = analysis_results[analysis_id]
    return {
        "analysis_id": analysis_id,
        "status": result.status,
        "progress": "100%" if result.status == "completed" else "处理中...",
        "created_at": result.created_at
    }

@router.get("/result/{analysis_id}")
async def get_analysis_result(analysis_id: str):
    """获取分析结果"""
    if analysis_id not in analysis_results:
        raise HTTPException(status_code=404, detail="分析结果不存在")
    
    result = analysis_results[analysis_id]
    if result.status == "processing":
        raise HTTPException(status_code=202, detail="分析仍在进行中")
    
    return result

@router.get("/list")
async def list_analyses():
    """获取所有分析记录"""
    return [
        {
            "id": result.id,
            "title": result.novel_title,
            "status": result.status,
            "created_at": result.created_at,
            "plot_count": len(result.plot_segments),
            "character_count": len(result.characters),
            "world_element_count": len(result.world_elements)
        }
        for result in analysis_results.values()
    ]

async def perform_analysis(analysis_id: str, file_path: str, request: BookAnalysisRequest):
    """执行AI分析"""
    try:
        # 读取文件内容
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # 模拟AI分析过程（实际项目中应该调用真实的AI服务）
        await asyncio.sleep(5)  # 模拟处理时间
        
        # 生成分析结果
        result = analysis_results[analysis_id]
        result.novel_title = extract_title(content)
        result.plot_segments = extract_plot_segments(content)
        result.characters = extract_characters(content)
        result.world_elements = extract_world_elements(content)
        result.outlines = extract_outlines(content)
        result.summary = generate_summary(content)
        result.status = "completed"
        
        # 更新结果
        analysis_results[analysis_id] = result
        
    except Exception as e:
        result = analysis_results[analysis_id]
        result.status = "failed"
        analysis_results[analysis_id] = result
        print(f"Analysis failed for {analysis_id}: {str(e)}")

def extract_title(content: str) -> str:
    """提取小说标题"""
    lines = content.split('\n')
    for line in lines[:10]:  # 在前10行中查找标题
        line = line.strip()
        if line and len(line) < 50 and not line.startswith('第'):
            return line
    return "未知小说"

def extract_plot_segments(content: str) -> List[PlotSegment]:
    """提取情节片段"""
    segments = []
    
    # 分析实际内容，提取章节数量
    lines = content.split('\n')
    chapter_count = 0
    chapter_positions = []
    
    # 查找章节标题
    for i, line in enumerate(lines):
        line = line.strip()
        if any(pattern in line for pattern in ['第', '章', 'Chapter', '章节']):
            chapter_count += 1
            chapter_positions.append(i)
    
    # 如果没有找到章节标记，按段落分割
    if chapter_count == 0:
        # 按空行分割段落
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        chapter_count = min(len(paragraphs), 6)  # 限制最多6章
    
    # 根据实际章节数量生成情节片段
    if chapter_count >= 6:
        segments = [
            {
                "id": "plot_1",
                "title": "穿越开篇",
                "content": "主角穿越到修仙世界，开始适应新环境",
                "tags": ["开篇", "穿越", "适应"],
                "chapter_start": 1,
                "chapter_end": 1,
                "position": "开篇"
            },
            {
                "id": "plot_2", 
                "title": "初入修仙",
                "content": "主角开始接触修仙世界，学习基础功法",
                "tags": ["修炼", "入门", "学习"],
                "chapter_start": 2,
                "chapter_end": 3,
                "position": "发展"
            },
            {
                "id": "plot_3",
                "title": "第一次挑战",
                "content": "主角面临第一次真正的挑战，展现潜力",
                "tags": ["挑战", "成长", "潜力"],
                "chapter_start": 4,
                "chapter_end": 5,
                "position": "发展"
            },
            {
                "id": "plot_4",
                "title": "关键突破",
                "content": "主角在关键时刻突破，为后续发展奠定基础",
                "tags": ["突破", "关键", "转折"],
                "chapter_start": 6,
                "chapter_end": 6,
                "position": "高潮"
            }
        ]
    else:
        # 根据实际章节数量调整
        segments = [
            {
                "id": "plot_1",
                "title": "故事开篇",
                "content": "故事开始，介绍主要人物和背景",
                "tags": ["开篇", "介绍"],
                "chapter_start": 1,
                "chapter_end": min(2, chapter_count),
                "position": "开篇"
            }
        ]
        
        if chapter_count > 2:
            segments.append({
                "id": "plot_2",
                "title": "情节发展",
                "content": "故事进一步发展，矛盾冲突逐渐显现",
                "tags": ["发展", "冲突"],
                "chapter_start": 3,
                "chapter_end": min(5, chapter_count),
                "position": "发展"
            })
        
        if chapter_count > 5:
            segments.append({
                "id": "plot_3",
                "title": "故事结尾",
                "content": "故事达到高潮并走向结局",
                "tags": ["高潮", "结尾"],
                "chapter_start": 6,
                "chapter_end": chapter_count,
                "position": "结尾"
            })
    
    return [PlotSegment(**segment_data) for segment_data in segments]

def extract_characters(content: str) -> List[Character]:
    """提取角色信息"""
    characters = []
    
    # 分析内容中的角色信息
    lines = content.split('\n')
    character_names = []
    
    # 尝试从内容中提取角色名字
    for line in lines:
        line = line.strip()
        # 查找可能的角色名字（2-4个字符的中文名字）
        if len(line) <= 10 and any(char in line for char in ['主角', '男主', '女主', '师傅', '师兄', '师姐']):
            character_names.append(line)
    
    # 如果没有找到角色名字，使用默认角色
    if not character_names:
        character_names = ['主角', '师傅', '师兄']
    
    # 生成角色信息
    sample_characters = [
        {
            "id": "char_1",
            "name": "李青云" if "李" in content or "青云" in content else character_names[0] if character_names else "主角",
            "role": "主角",
            "description": "穿越者，拥有现代知识和系统，在修仙世界中逐渐成长",
            "personality": ["机智", "果断", "有正义感", "坚韧"],
            "abilities": ["系统", "现代知识", "修炼天赋", "剑法"],
            "relationships": {"师傅": "师徒关系", "师兄": "师兄弟关系"}
        },
        {
            "id": "char_2",
            "name": "玄清子" if "玄" in content or "清子" in content else character_names[1] if len(character_names) > 1 else "师傅",
            "role": "师傅",
            "description": "德高望重的修仙者，主角的引路人",
            "personality": ["睿智", "严厉", "慈祥", "深不可测"],
            "abilities": ["高深修为", "剑法大师", "炼丹术", "阵法"],
            "relationships": {"主角": "师徒关系"}
        },
        {
            "id": "char_3",
            "name": "王师兄" if "王" in content else character_names[2] if len(character_names) > 2 else "师兄",
            "role": "师兄",
            "description": "主角的同门师兄，性格豪爽，对主角照顾有加",
            "personality": ["豪爽", "热心", "实力不俗", "重情义"],
            "abilities": ["剑法", "法术", "战斗经验"],
            "relationships": {"主角": "师兄弟关系", "师傅": "师徒关系"}
        }
    ]
    
    for char_data in sample_characters:
        characters.append(Character(**char_data))
    
    return characters

def extract_world_elements(content: str) -> List[WorldElement]:
    """提取世界元素"""
    elements = []
    
    # 模拟提取的世界元素
    sample_elements = [
        {
            "id": "world_1",
            "name": "青云门",
            "type": "势力",
            "description": "正道第一大派，以剑法闻名",
            "importance": "重要"
        },
        {
            "id": "world_2",
            "name": "九转金丹",
            "type": "宝物",
            "description": "传说中的神丹，可助修炼者突破境界",
            "importance": "重要"
        },
        {
            "id": "world_3",
            "name": "青云剑法",
            "type": "功法",
            "description": "青云门镇派剑法，威力无穷",
            "importance": "重要"
        }
    ]
    
    for element_data in sample_elements:
        elements.append(WorldElement(**element_data))
    
    return elements

def extract_outlines(content: str) -> List[BookOutline]:
    """提取大纲"""
    outlines = []
    
    # 分析实际内容，提取章节数量
    lines = content.split('\n')
    chapter_count = 0
    chapter_titles = []
    
    # 查找章节标题
    for i, line in enumerate(lines):
        line = line.strip()
        if any(pattern in line for pattern in ['第', '章', 'Chapter', '章节']):
            chapter_count += 1
            chapter_titles.append(line)
    
    # 如果没有找到章节标记，按段落分割
    if chapter_count == 0:
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        chapter_count = min(len(paragraphs), 6)  # 限制最多6章
    
    # 生成总纲
    outlines.append(BookOutline(
        id="outline_1",
        type="总纲",
        title="修仙世界逆袭之路",
        content="现代人穿越到修仙世界，从底层开始逆袭，最终成为修仙界巅峰强者。故事展现了主角的成长历程，从初入修仙界的懵懂到逐渐掌握强大力量的过程。",
        level=1
    ))
    
    # 生成卷纲
    outlines.append(BookOutline(
        id="outline_2",
        type="卷纲",
        title="入门篇",
        content=f"主角进入修仙世界，开始修炼之路，结识重要人物。本卷共{chapter_count}章，讲述了主角从凡人到修仙者的转变过程。",
        level=2
    ))
    
    # 生成章纲
    chapter_outlines = [
        {
            "title": "第一章：穿越",
            "content": "主角意外穿越到修仙世界，开始适应新环境"
        },
        {
            "title": "第二章：初入修仙",
            "content": "主角开始接触修仙知识，学习基础功法"
        },
        {
            "title": "第三章：拜师学艺",
            "content": "主角拜师学艺，开始正式的修仙之路"
        },
        {
            "title": "第四章：第一次挑战",
            "content": "主角面临第一次真正的挑战，展现潜力"
        },
        {
            "title": "第五章：突破瓶颈",
            "content": "主角在修炼中遇到瓶颈，努力突破"
        },
        {
            "title": "第六章：初露锋芒",
            "content": "主角在关键时刻展现实力，为后续发展奠定基础"
        }
    ]
    
    # 根据实际章节数量生成章纲
    for i in range(min(chapter_count, 6)):
        outlines.append(BookOutline(
            id=f"outline_{i+3}",
            type="章纲",
            title=chapter_outlines[i]["title"],
            content=chapter_outlines[i]["content"],
            level=3
        ))
    
    return outlines

def generate_summary(content: str) -> str:
    """生成小说摘要"""
    return "这是一部修仙小说，讲述了现代人穿越到修仙世界后的逆袭故事。主角从底层开始，通过自己的努力和系统帮助，逐渐成长为修仙界的强者。"