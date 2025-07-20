"""
小说拆书分析器
用于分析上传的小说文本，提取情节、人物、世界观等信息
"""

import re
import logging
import json
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import asyncio

logger = logging.getLogger(__name__)

class PlotTag(Enum):
    """情节标签"""
    OPENING = "开篇"
    FUNNY = "爆笑"
    ABSURD = "无厘头"
    ROMANTIC = "色色"
    ACTION = "打斗"
    MYSTERY = "悬疑"
    EMOTIONAL = "感情"
    ADVENTURE = "冒险"
    CONFLICT = "冲突"
    CLIMAX = "高潮"
    RESOLUTION = "解决"

@dataclass
class PlotSegment:
    """情节片段"""
    content: str
    chapter_range: Tuple[int, int]  # (开始章节, 结束章节)
    tags: List[PlotTag]
    summary: str
    characters_involved: List[str]
    importance_score: float  # 0-10分

@dataclass
class Character:
    """人物信息"""
    name: str
    role: str  # 主角、配角、反派等
    description: str
    first_appearance: int  # 首次出现章节
    relationships: Dict[str, str]  # 与其他角色的关系
    abilities: List[str]  # 能力、技能
    personality: List[str]  # 性格特点

@dataclass
class WorldElement:
    """世界观元素"""
    name: str
    type: str  # 势力、宝物、功法、地点等
    description: str
    first_mention: int  # 首次提及章节
    importance: str  # 重要程度
    related_characters: List[str]

@dataclass
class ChapterOutline:
    """章节大纲"""
    chapter_number: int
    title: str
    summary: str
    key_events: List[str]
    characters: List[str]
    new_elements: List[str]  # 新出现的世界观元素

@dataclass
class VolumeOutline:
    """卷大纲"""
    volume_number: int
    title: str
    summary: str
    chapter_range: Tuple[int, int]
    main_plot: str
    key_characters: List[str]

@dataclass
class BookAnalysisResult:
    """拆书分析结果"""
    title: str
    author: str
    total_chapters: int
    word_count: int
    
    # 总纲
    overall_plot: str
    main_theme: str
    genre: List[str]
    
    # 卷纲
    volumes: List[VolumeOutline]
    
    # 章纲
    chapters: List[ChapterOutline]
    
    # 情节分析
    plot_segments: List[PlotSegment]
    
    # 人物分析
    characters: List[Character]
    
    # 世界观
    world_elements: List[WorldElement]
    
    # 分析统计
    analysis_stats: Dict[str, Any]

class BookAnalyzer:
    """小说拆书分析器"""
    
    def __init__(self, llm_service):
        self.llm_service = llm_service
        self.logger = logging.getLogger(__name__)
    
    async def analyze_book(self, text_content: str, filename: str = "") -> BookAnalysisResult:
        """
        分析整本小说
        
        Args:
            text_content: 小说文本内容
            filename: 文件名
            
        Returns:
            BookAnalysisResult: 分析结果
        """
        self.logger.info(f"开始分析小说: {filename}")
        
        # 1. 预处理文本
        processed_text = self._preprocess_text(text_content)
        
        # 2. 分章节
        chapters = self._split_chapters(processed_text)
        
        # 3. 基础信息提取
        basic_info = await self._extract_basic_info(processed_text, filename)
        
        # 4. 并行分析各个方面
        tasks = [
            self._analyze_overall_plot(processed_text),
            self._analyze_characters(chapters),
            self._analyze_world_elements(chapters),
            self._analyze_plot_segments(chapters),
            self._generate_chapter_outlines(chapters),
            self._generate_volume_outlines(chapters)
        ]
        
        results = await asyncio.gather(*tasks)
        
        overall_plot, characters, world_elements, plot_segments, chapter_outlines, volume_outlines = results
        
        # 5. 生成分析统计
        stats = self._generate_analysis_stats(
            chapters, characters, world_elements, plot_segments
        )
        
        # 6. 组装结果
        result = BookAnalysisResult(
            title=basic_info["title"],
            author=basic_info["author"],
            total_chapters=len(chapters),
            word_count=len(processed_text),
            overall_plot=overall_plot["summary"],
            main_theme=overall_plot["theme"],
            genre=overall_plot["genre"],
            volumes=volume_outlines,
            chapters=chapter_outlines,
            plot_segments=plot_segments,
            characters=characters,
            world_elements=world_elements,
            analysis_stats=stats
        )
        
        self.logger.info(f"小说分析完成: {basic_info['title']}")
        return result
    
    def _preprocess_text(self, text: str) -> str:
        """预处理文本"""
        # 清理文本
        text = re.sub(r'\r\n', '\n', text)
        text = re.sub(r'\r', '\n', text)
        text = re.sub(r'\n{3,}', '\n\n', text)  # 合并多个换行
        text = re.sub(r'[ \t]+', ' ', text)  # 合并多个空格
        
        return text.strip()
    
    def _split_chapters(self, text: str) -> List[Dict[str, Any]]:
        """分割章节"""
        chapters = []
        
        # 常见的章节标题模式
        chapter_patterns = [
            r'第[一二三四五六七八九十百千万\d]+章[：:\s]*(.+?)(?=\n)',
            r'第[一二三四五六七八九十百千万\d]+回[：:\s]*(.+?)(?=\n)',
            r'Chapter\s*\d+[：:\s]*(.+?)(?=\n)',
            r'章节\s*\d+[：:\s]*(.+?)(?=\n)',
            r'\d+[\.、]\s*(.+?)(?=\n)'
        ]
        
        # 尝试匹配章节
        chapter_matches = []
        for pattern in chapter_patterns:
            matches = list(re.finditer(pattern, text, re.IGNORECASE | re.MULTILINE))
            if matches:
                chapter_matches = matches
                break
        
        if not chapter_matches:
            # 如果没有找到章节标题，按段落分割
            paragraphs = text.split('\n\n')
            for i, para in enumerate(paragraphs):
                if len(para.strip()) > 100:  # 只保留较长的段落
                    chapters.append({
                        'number': i + 1,
                        'title': f'段落 {i + 1}',
                        'content': para.strip(),
                        'start_pos': 0,
                        'end_pos': len(para)
                    })
        else:
            # 根据章节标题分割
            for i, match in enumerate(chapter_matches):
                chapter_num = i + 1
                chapter_title = match.group(1).strip() if match.groups() else f'章节 {chapter_num}'
                
                start_pos = match.end()
                end_pos = chapter_matches[i + 1].start() if i + 1 < len(chapter_matches) else len(text)
                
                content = text[start_pos:end_pos].strip()
                
                chapters.append({
                    'number': chapter_num,
                    'title': chapter_title,
                    'content': content,
                    'start_pos': start_pos,
                    'end_pos': end_pos
                })
        
        return chapters
    
    async def _extract_basic_info(self, text: str, filename: str) -> Dict[str, str]:
        """提取基础信息"""
        # 从文本开头提取标题和作者
        first_part = text[:2000]  # 取前2000字符
        
        prompt = f"""
        请从以下小说文本开头提取基础信息：
        
        文件名：{filename}
        文本开头：
        {first_part}
        
        请提取：
        1. 小说标题
        2. 作者名字（如果有）
        
        请以JSON格式返回：
        {{
            "title": "小说标题",
            "author": "作者名字"
        }}
        """
        
        try:
            response = await self.llm_service.generate_response(prompt)
            import json
            info = json.loads(response)
            return {
                "title": info.get("title", filename or "未知标题"),
                "author": info.get("author", "未知作者")
            }
        except Exception as e:
            self.logger.warning(f"提取基础信息失败: {e}")
            return {
                "title": filename or "未知标题",
                "author": "未知作者"
            }
    
    async def _analyze_overall_plot(self, text: str) -> Dict[str, Any]:
        """分析总体情节"""
        # 取文本的开头、中间和结尾部分进行分析
        text_length = len(text)
        sample_size = min(3000, text_length // 3)
        
        beginning = text[:sample_size]
        middle = text[text_length//2 - sample_size//2:text_length//2 + sample_size//2]
        ending = text[-sample_size:]
        
        prompt = f"""
        请分析以下小说的总体情节：
        
        开头部分：
        {beginning}
        
        中间部分：
        {middle}
        
        结尾部分：
        {ending}
        
        请分析并返回JSON格式：
        {{
            "summary": "整体剧情概述",
            "theme": "主要主题",
            "genre": ["类型1", "类型2"],
            "main_conflict": "主要冲突",
            "resolution": "解决方式"
        }}
        """
        
        try:
            response = await self.llm_service.generate_response(prompt)
            return json.loads(response)
        except Exception as e:
            self.logger.warning(f"分析总体情节失败: {e}")
            return {
                "summary": "情节分析失败",
                "theme": "未知主题",
                "genre": ["未知"],
                "main_conflict": "未知冲突",
                "resolution": "未知解决方式"
            }
    
    async def _analyze_characters(self, chapters: List[Dict]) -> List[Character]:
        """分析人物"""
        characters = []
        
        # 分批处理章节，避免文本过长
        batch_size = 5
        for i in range(0, len(chapters), batch_size):
            batch = chapters[i:i + batch_size]
            batch_text = "\n\n".join([f"第{ch['number']}章 {ch['title']}\n{ch['content'][:1000]}" for ch in batch])
            
            prompt = f"""
            请从以下章节中提取人物信息：
            
            {batch_text}
            
            请识别所有出现的人物，并返回JSON格式：
            {{
                "characters": [
                    {{
                        "name": "人物名字",
                        "role": "主角/配角/反派/路人",
                        "description": "人物描述",
                        "first_appearance": {i+1},
                        "relationships": {{"关系对象": "关系类型"}},
                        "abilities": ["能力1", "能力2"],
                        "personality": ["性格1", "性格2"]
                    }}
                ]
            }}
            """
            
            try:
                response = await self.llm_service.generate_response(prompt)
                batch_result = json.loads(response)
                
                for char_data in batch_result.get("characters", []):
                    character = Character(
                        name=char_data["name"],
                        role=char_data["role"],
                        description=char_data["description"],
                        first_appearance=char_data["first_appearance"],
                        relationships=char_data["relationships"],
                        abilities=char_data["abilities"],
                        personality=char_data["personality"]
                    )
                    characters.append(character)
                    
            except Exception as e:
                self.logger.warning(f"分析人物失败 (批次 {i//batch_size + 1}): {e}")
        
        # 去重和合并相同人物
        unique_characters = self._merge_duplicate_characters(characters)
        return unique_characters
    
    async def _analyze_world_elements(self, chapters: List[Dict]) -> List[WorldElement]:
        """分析世界观元素"""
        world_elements = []
        
        # 分批处理章节
        batch_size = 5
        for i in range(0, len(chapters), batch_size):
            batch = chapters[i:i + batch_size]
            batch_text = "\n\n".join([f"第{ch['number']}章 {ch['title']}\n{ch['content'][:1000]}" for ch in batch])
            
            prompt = f"""
            请从以下章节中提取世界观元素（势力、宝物、功法、地点等）：
            
            {batch_text}
            
            请返回JSON格式：
            {{
                "world_elements": [
                    {{
                        "name": "元素名称",
                        "type": "势力/宝物/功法/地点/其他",
                        "description": "详细描述",
                        "first_mention": {i+1},
                        "importance": "重要/一般/次要",
                        "related_characters": ["相关人物1", "相关人物2"]
                    }}
                ]
            }}
            """
            
            try:
                response = await self.llm_service.generate_response(prompt)
                batch_result = json.loads(response)
                
                for element_data in batch_result.get("world_elements", []):
                    element = WorldElement(
                        name=element_data["name"],
                        type=element_data["type"],
                        description=element_data["description"],
                        first_mention=element_data["first_mention"],
                        importance=element_data["importance"],
                        related_characters=element_data["related_characters"]
                    )
                    world_elements.append(element)
                    
            except Exception as e:
                self.logger.warning(f"分析世界观元素失败 (批次 {i//batch_size + 1}): {e}")
        
        return world_elements
    
    async def _analyze_plot_segments(self, chapters: List[Dict]) -> List[PlotSegment]:
        """分析情节片段"""
        plot_segments = []
        
        # 每3-5章作为一个情节片段分析
        segment_size = 4
        for i in range(0, len(chapters), segment_size):
            segment_chapters = chapters[i:i + segment_size]
            segment_text = "\n\n".join([f"第{ch['number']}章 {ch['title']}\n{ch['content'][:800]}" for ch in segment_chapters])
            
            start_chapter = segment_chapters[0]['number']
            end_chapter = segment_chapters[-1]['number']
            
            prompt = f"""
            请分析以下情节片段，识别其中的精彩情节：
            
            {segment_text}
            
            请特别关注：
            1. 爆笑、无厘头的情节
            2. 色色、浪漫的情节  
            3. 打斗、冒险的情节
            4. 悬疑、冲突的情节
            5. 感情戏、高潮情节
            
            请返回JSON格式：
            {{
                "plot_segments": [
                    {{
                        "content": "情节内容摘要",
                        "summary": "情节简述",
                        "tags": ["开篇", "爆笑", "无厘头", "色色", "打斗", "悬疑", "感情", "冒险", "冲突", "高潮", "解决"],
                        "characters_involved": ["涉及人物1", "涉及人物2"],
                        "importance_score": 8.5
                    }}
                ]
            }}
            """
            
            try:
                response = await self.llm_service.generate_response(prompt)
                batch_result = json.loads(response)
                
                for segment_data in batch_result.get("plot_segments", []):
                    # 转换标签为枚举
                    tags = []
                    for tag_str in segment_data.get("tags", []):
                        for plot_tag in PlotTag:
                            if plot_tag.value == tag_str:
                                tags.append(plot_tag)
                                break
                    
                    segment = PlotSegment(
                        content=segment_data["content"],
                        chapter_range=(start_chapter, end_chapter),
                        tags=tags,
                        summary=segment_data["summary"],
                        characters_involved=segment_data["characters_involved"],
                        importance_score=segment_data["importance_score"]
                    )
                    plot_segments.append(segment)
                    
            except Exception as e:
                self.logger.warning(f"分析情节片段失败 (章节 {start_chapter}-{end_chapter}): {e}")
        
        return plot_segments
    
    async def _generate_chapter_outlines(self, chapters: List[Dict]) -> List[ChapterOutline]:
        """生成章节大纲"""
        chapter_outlines = []
        
        for chapter in chapters:
            prompt = f"""
            请为以下章节生成大纲：
            
            第{chapter['number']}章 {chapter['title']}
            {chapter['content'][:1500]}
            
            请返回JSON格式：
            {{
                "summary": "章节概述",
                "key_events": ["关键事件1", "关键事件2"],
                "characters": ["出现人物1", "出现人物2"],
                "new_elements": ["新出现的世界观元素1", "新出现的世界观元素2"]
            }}
            """
            
            try:
                response = await self.llm_service.generate_response(prompt)
                outline_data = json.loads(response)
                
                outline = ChapterOutline(
                    chapter_number=chapter['number'],
                    title=chapter['title'],
                    summary=outline_data["summary"],
                    key_events=outline_data["key_events"],
                    characters=outline_data["characters"],
                    new_elements=outline_data["new_elements"]
                )
                chapter_outlines.append(outline)
                
            except Exception as e:
                self.logger.warning(f"生成章节大纲失败 (第{chapter['number']}章): {e}")
                # 创建默认大纲
                outline = ChapterOutline(
                    chapter_number=chapter['number'],
                    title=chapter['title'],
                    summary="大纲生成失败",
                    key_events=[],
                    characters=[],
                    new_elements=[]
                )
                chapter_outlines.append(outline)
        
        return chapter_outlines
    
    async def _generate_volume_outlines(self, chapters: List[Dict]) -> List[VolumeOutline]:
        """生成卷大纲"""
        volume_outlines = []
        
        # 假设每20章为一卷
        volume_size = 20
        volume_num = 1
        
        for i in range(0, len(chapters), volume_size):
            volume_chapters = chapters[i:i + volume_size]
            volume_text = "\n\n".join([f"第{ch['number']}章 {ch['title']}\n{ch['content'][:500]}" for ch in volume_chapters[:5]])  # 只取前5章分析
            
            start_chapter = volume_chapters[0]['number']
            end_chapter = volume_chapters[-1]['number']
            
            prompt = f"""
            请为以下卷生成大纲：
            
            第{volume_num}卷 (第{start_chapter}-{end_chapter}章)
            {volume_text}
            
            请返回JSON格式：
            {{
                "title": "卷标题",
                "summary": "卷概述",
                "main_plot": "主要剧情",
                "key_characters": ["主要人物1", "主要人物2"]
            }}
            """
            
            try:
                response = await self.llm_service.generate_response(prompt)
                volume_data = json.loads(response)
                
                outline = VolumeOutline(
                    volume_number=volume_num,
                    title=volume_data["title"],
                    summary=volume_data["summary"],
                    chapter_range=(start_chapter, end_chapter),
                    main_plot=volume_data["main_plot"],
                    key_characters=volume_data["key_characters"]
                )
                volume_outlines.append(outline)
                
            except Exception as e:
                self.logger.warning(f"生成卷大纲失败 (第{volume_num}卷): {e}")
                # 创建默认大纲
                outline = VolumeOutline(
                    volume_number=volume_num,
                    title=f"第{volume_num}卷",
                    summary="大纲生成失败",
                    chapter_range=(start_chapter, end_chapter),
                    main_plot="未知剧情",
                    key_characters=[]
                )
                volume_outlines.append(outline)
            
            volume_num += 1
        
        return volume_outlines
    
    def _merge_duplicate_characters(self, characters: List[Character]) -> List[Character]:
        """合并重复的人物"""
        unique_chars = {}
        
        for char in characters:
            if char.name in unique_chars:
                # 合并信息
                existing = unique_chars[char.name]
                existing.relationships.update(char.relationships)
                existing.abilities.extend([a for a in char.abilities if a not in existing.abilities])
                existing.personality.extend([p for p in char.personality if p not in existing.personality])
                if char.first_appearance < existing.first_appearance:
                    existing.first_appearance = char.first_appearance
            else:
                unique_chars[char.name] = char
        
        return list(unique_chars.values())
    
    def _generate_analysis_stats(self, chapters: List[Dict], characters: List[Character], 
                               world_elements: List[WorldElement], plot_segments: List[PlotSegment]) -> Dict[str, Any]:
        """生成分析统计"""
        # 统计各种标签的情节数量
        tag_counts = {}
        for segment in plot_segments:
            for tag in segment.tags:
                tag_counts[tag.value] = tag_counts.get(tag.value, 0) + 1
        
        # 统计人物角色分布
        role_counts = {}
        for char in characters:
            role_counts[char.role] = role_counts.get(char.role, 0) + 1
        
        # 统计世界观元素类型分布
        element_type_counts = {}
        for element in world_elements:
            element_type_counts[element.type] = element_type_counts.get(element.type, 0) + 1
        
        return {
            "total_chapters": len(chapters),
            "total_characters": len(characters),
            "total_world_elements": len(world_elements),
            "total_plot_segments": len(plot_segments),
            "plot_tag_distribution": tag_counts,
            "character_role_distribution": role_counts,
            "world_element_type_distribution": element_type_counts,
            "average_chapter_length": sum(len(ch['content']) for ch in chapters) // len(chapters) if chapters else 0,
            "analysis_timestamp": asyncio.get_event_loop().time()
        }