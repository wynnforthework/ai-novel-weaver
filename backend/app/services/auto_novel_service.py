"""
自动小说生成服务
"""
import json
import time
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from ..core.agents.config_architect import ConfigArchitectAgent

from ..core.agents.content import ContentAgent
from ..services.llm_service import LLMService
from ..services.novel_service import NovelService
from ..services.chapter_service import ChapterService
from ..db.models.novel import Novel
from ..crud.novel import create_novel
from ..schemas.novel import NovelCreate, ChapterCreateConfig
from ..utils.json_utils import extract_json_from_string
from ..core.config_manager import get_config_manager
import logging

logger = logging.getLogger(__name__)

# 获取配置管理器
_config_manager = get_config_manager()

class AutoNovelGenerationService:
    """自动小说生成服务"""
    
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service
        self.config_architect = ConfigArchitectAgent(llm_service)
        self.content_agent = ContentAgent(llm_service)
        self.novel_service = NovelService(llm_service)
        self.chapter_service = ChapterService(llm_service)
        
        # 用于跟踪生成进度
        self.generation_progress = {
            "status": "idle",
            "current_step": "",
            "progress": 0,
            "total_steps": 0,
            "error": None,
            "chapters_generated": 0,
            "total_chapters": 0,
            "start_time": None,
            "chapter_completion_times": [],
            "estimated_completion": None
        }
    
    def get_progress(self) -> Dict[str, Any]:
        """获取当前生成进度"""
        return self.generation_progress.copy()
    
    def _update_progress(self, step: str, progress: int, total_steps: int, chapters_generated: int = 0, total_chapters: int = 0):
        """更新生成进度"""
        self.generation_progress.update({
            "current_step": step,
            "progress": progress,
            "total_steps": total_steps,
            "chapters_generated": chapters_generated,
            "total_chapters": total_chapters
        })
        
        # 计算预计完成时间
        if self.generation_progress["start_time"] and chapters_generated > 0:
            elapsed_time = time.time() - self.generation_progress["start_time"]
            avg_time_per_chapter = elapsed_time / chapters_generated
            remaining_chapters = total_chapters - chapters_generated
            estimated_remaining = remaining_chapters * avg_time_per_chapter
            self.generation_progress["estimated_completion"] = time.time() + estimated_remaining
    
    def _add_chapter_completion_time(self, chapter_number: int, chapter_title: str):
        """添加章节完成时间记录"""
        current_time = time.time()
        completion_time = current_time - self.generation_progress["start_time"] if self.generation_progress["start_time"] else 0
        
        self.generation_progress["chapter_completion_times"].append({
            "chapter": chapter_number,
            "title": chapter_title,
            "completion_time": completion_time,
            "timestamp": current_time
        })
        
        # 只保留最近的10个记录
        if len(self.generation_progress["chapter_completion_times"]) > 10:
            self.generation_progress["chapter_completion_times"] = self.generation_progress["chapter_completion_times"][-10:]
    
    async def generate_complete_novel(self, db: Session, idea: str, target_chapters: int = 10) -> Dict[str, Any]:
        """基于想法生成完整小说"""
        try:
            self.generation_progress["status"] = "generating"
            self.generation_progress["start_time"] = time.time()
            self.generation_progress["chapter_completion_times"] = []
            
            # 1. 生成小说配置
            self._update_progress("正在生成小说配置", 1, 5, 0, target_chapters)
            config = await self._generate_novel_config(idea)
            
            # 2. 创建小说
            self._update_progress("正在创建小说", 2, 5, 0, target_chapters)
            novel = await self._create_novel_from_config(db, config)
            
            # 3. 生成章节
            self._update_progress("正在生成章节", 3, 5, 0, target_chapters)
            await self._generate_chapters(db, novel, target_chapters)
            
            # 4. 完成
            self._update_progress("生成完成", 5, 5, target_chapters, target_chapters)
            self.generation_progress["status"] = "completed"
            
            return {
                "success": True,
                "novel_id": novel.id,
                "title": novel.title,
                "chapters_generated": target_chapters,
                "total_time": time.time() - self.generation_progress["start_time"]
            }
            
        except Exception as e:
            logger.error(f"生成完整小说失败: {str(e)}")
            self.generation_progress["status"] = "error"
            self.generation_progress["error"] = str(e)
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _generate_novel_config(self, idea: str) -> Dict[str, Any]:
        """基于想法生成小说配置"""
        logger.info("开始生成小说配置")
        
        # 使用集中化配置管理器的配置
        default_config = {
            "novel_config": {
                "basic_settings": {
                    "title": "未命名小说",
                    "total_word_count": _config_manager.get_target_word_count(),
                    "chapter_word_count": _config_manager.get_auto_novel_chapter_word_count(),
                    "writing_style": "现代小说",
                    "narrative_perspective": "第三人称",
                    "central_theme": "未知主题"
                },
                "world_building": {
                    "era_setting": "现代",
                    "world_map": [],
                    "power_system": {},
                    "social_structure": "现代社会",
                    "special_rules": []
                },
                "plot_structure": {
                    "central_conflict": "未知冲突",
                    "core_hook": "未知悬念",
                    "main_quest": "未知任务",
                    "ending_type": "开放结局"
                },
                "character_system": {
                    "protagonist": {
                        "name": "主角",
                        "appearance": "普通人",
                        "personality_traits": ["勇敢", "善良"],
                        "motivation": "未知动机",
                        "growth_arc": "成长历程",
                        "special_ability": "无"
                    },
                    "antagonists": [],
                    "supporting_characters": []
                },
                "publication_settings": {
                    "chapter_structure": {"hook_requirements": "悬念设置", "cliffhanger_frequency": "适中"},
                    "market_positioning": {"target_audience": "所有读者", "genre_tags": ["小说"], "competitive_analysis": "独特故事"}
                },
                "creative_elements": {
                    "signature_features": [],
                    "cultural_references": [],
                    "unique_settings": []
                }
            }
        }
        
        # 使用ConfigArchitectAgent生成配置
        command = f"""
请根据以下想法生成完整的小说配置：

想法：{idea}

要求：
1. 根据想法确定小说的标题、主题、类型
2. 构建合适的世界观和背景设定
3. 设计主要角色和冲突
4. 确定写作风格和叙述视角
5. 生成完整的小说配置JSON

请生成一个完整且逻辑自洽的小说配置。
"""
        
        response = self.config_architect.execute(command, default_config)
        
        try:
            # 尝试解析JSON响应
            json_str = extract_json_from_string(response)
            if json_str:
                config = json.loads(json_str)
                logger.info("小说配置生成成功")
                return config
            else:
                logger.warning("无法解析配置JSON，使用默认配置")
                return default_config
        except Exception as e:
            logger.error(f"解析配置失败: {e}")
            return default_config
    
    async def _create_novel_from_config(self, db: Session, config: Dict[str, Any]) -> Novel:
        """从配置创建小说"""
        logger.info("开始创建小说")
        
        novel_config = config.get("novel_config", {})
        basic_settings = novel_config.get("basic_settings", {})
        
        # 创建小说
        novel_data = NovelCreate(
            title=basic_settings.get("title", "未命名小说"),
            high_level_concept=basic_settings.get("central_theme", "未知主题"),
            config={
                "language": _config_manager.get_language(),
                "word_count_min": _config_manager.get_chapter_word_count_min(),
                "target_word_count": _config_manager.get_target_word_count(),
                "chapters_per_arc": _config_manager.get_chapters_per_arc(),
                "chapter_word_count": _config_manager.get_auto_novel_chapter_word_count(),
                "novel_config": novel_config  # 保存完整的配置
            }
        )
        
        novel = create_novel(db, novel_data)
        db.commit()
        
        logger.info(f"小说创建成功: {novel.title}")
        return novel
    
    async def _generate_chapters(self, db: Session, novel: Novel, target_chapters: int):
        """生成章节"""
        logger.info(f"开始生成 {target_chapters} 个章节")
        
        # 创建第一个卷和情节段
        volume = await self.novel_service.create_volume(db, novel.id, "第一卷", "故事开始")
        arc = await self.novel_service.create_arc(db, volume.id, "第一段", "故事开始")
        
        # 生成章节
        for i in range(target_chapters):
            chapter_number = i + 1
            self._update_progress(f"正在生成第{chapter_number}章", 3, 5, i, target_chapters)
            
            config = ChapterCreateConfig(
                summary=f"第{chapter_number}章的内容",
                word_count_min=_config_manager.get_auto_novel_chapter_word_count(),
                existing_title=f"第{chapter_number}章",
                language=_config_manager.get_language()
            )
            
            chapter = self.chapter_service.create_chapter(db, arc, config)
            
            # 记录章节完成时间
            self._add_chapter_completion_time(chapter_number, chapter.title)
            
            logger.info(f"生成完成第{chapter_number}章: {chapter.title}")
        
        logger.info(f"所有章节生成完成")
    
    def stop_generation(self):
        """停止生成"""
        self.generation_progress["status"] = "stopped"
        logger.info("自动小说生成已停止")
    
    async def _generate_txt_export(self, db: Session, novel: Novel) -> str:
        """生成小说TXT导出内容"""
        try:
            # 获取小说的所有章节
            from ...crud.novel import get_novel_with_details
            novel_with_details = get_novel_with_details(db, novel.id)
            
            if not novel_with_details:
                return f"# {novel.title}\n\n小说内容获取失败"
            
            txt_content = f"# {novel.title}\n\n"
            
            # 添加小说基本信息
            txt_content += f"作者：AI Novel Weaver\n"
            txt_content += f"类型：{novel.high_level_concept or '未知'}\n"
            txt_content += f"生成时间：{novel.created_at.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            txt_content += "=" * 50 + "\n\n"
            
            # 遍历所有卷、情节段和章节
            for volume in novel_with_details.volumes:
                txt_content += f"# {volume.title}\n\n"
                
                for arc in volume.arcs:
                    txt_content += f"## {arc.title}\n\n"
                    
                    for chapter in arc.chapters:
                        txt_content += f"### {chapter.title}\n\n"
                        
                        # 添加章节摘要
                        if chapter.summary:
                            txt_content += f"**摘要：**{chapter.summary}\n\n"
                        
                        # 添加章节内容
                        if chapter.content:
                            txt_content += chapter.content + "\n\n"
                        else:
                            txt_content += "*[章节内容待生成]*\n\n"
                        
                        txt_content += "-" * 30 + "\n\n"
            
            return txt_content
            
        except Exception as e:
            logger.error(f"生成TXT导出失败: {str(e)}")
            return f"# {novel.title}\n\n生成TXT文件时发生错误: {str(e)}" 