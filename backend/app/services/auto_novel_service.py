"""
自动小说生成服务
实现从想法到完整小说的全自动化流程
"""
from typing import Dict, List, Optional, Any, Callable
import json
import logging
import asyncio
from datetime import datetime
import time

from ..core.orchestrator.agent_coordinator import AgentCoordinator
from sqlalchemy.orm import Session
from ..models.novel import Novel
from ..services.llm_service import LLMService, TaskType
from ..services.novel_structure_service import NovelStructureService
from ..crud.novel import create_novel
from ..schemas.novel import NovelCreate, ChapterCreateConfig
from ..core.agents.config_architect import ConfigArchitectAgent
from ..utils.json_utils import extract_json_from_string

logger = logging.getLogger(__name__)

class AutoNovelGenerationService:
    """自动小说生成服务"""
    
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service
        self.agent_sessions = {}  # 存储智能体会话ID
        self.config_architect = ConfigArchitectAgent(llm_service)
        self.structure_service = NovelStructureService(llm_service)
    
    async def generate_complete_novel(
        self,
        db: Session,
        idea: str,
        target_chapters: int = 50,
        auto_create_content: bool = True,
        progress_callback: Optional[Callable] = None,
        title: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        完整的自动小说生成流程 - 使用智能体协调器
        
        Args:
            db: 数据库会话
            idea: 用户的想法
            target_chapters: 目标章节数
            auto_create_content: 是否自动创建正文
            progress_callback: 进度回调函数
        
        Returns:
            包含生成结果的字典
        """
        novel = None
        coordinator = None
        try:
            logger.info(f"🚀 开始自动生成小说，想法: {idea}")
            logger.info(f"📊 目标章节数: {target_chapters}, 自动创建内容: {auto_create_content}")
            
            # 初始化进度
            self._update_progress(progress_callback, 0, f"正在初始化小说生成 (目标: {target_chapters}章)...", {
                "current_chapter": 0,
                "total_chapters": target_chapters
            })

            # 生成小说配置
            logger.info("📝 生成小说配置...")
            config = await self._generate_novel_config(db, idea)
            
            # 检查配置生成是否成功
            if not config or not config.get('novel_config', {}).get('basic_settings', {}).get('title'):
                logger.error("❌ 小说配置生成失败")
                raise Exception("小说配置生成失败，无法继续")
            
            logger.info(f"✅ 小说配置生成成功: {config.get('novel_config', {}).get('basic_settings', {}).get('title')}")
            
            # 添加延迟以避免速率限制
            logger.info("⏳ 等待5秒以避免API速率限制...")
            await asyncio.sleep(5)
            
            # 创建小说
            logger.info("📚 创建小说...")
            novel = await self._create_novel_from_config(db, config, title)
            
            if not novel:
                logger.error("❌ 小说创建失败")
                raise Exception("小说创建失败，无法继续")
            
            logger.info(f"✅ 小说创建成功: {novel.title} (ID: {novel.id})")

            # 立即通知前端小说ID，用于流水线监控
            self._update_progress(progress_callback, 0, f"小说创建成功，开始初始化...", {
                "current_chapter": 0,
                "total_chapters": target_chapters,
                "novel_id": novel.id,  # 关键：立即传递novel_id
                "novel_title": novel.title
            })

            # 初始化智能体协调器
            logger.info("🤖 初始化智能体协调器...")
            from ..core.orchestrator.agent_coordinator import AgentCoordinator
            coordinator = AgentCoordinator(self.llm_service, novel.id)
            
            # 使用协调器初始化小说
            logger.info("🔄 使用协调器初始化小说...")
            init_result = coordinator.initialize_novel(idea, config, db)
            if not init_result.get("status") == "success":
                logger.error(f"❌ 智能体协调器初始化失败: {init_result.get('message', '未知错误')}")
                raise Exception(f"智能体协调器初始化失败: {init_result.get('message', '未知错误')}")
            
            logger.info("✅ 智能体协调器初始化成功")
            
            # 生成小说结构
            logger.info("🏗️ 生成小说结构...")
            structure_result = await self._generate_novel_structure_with_coordinator(db, novel, coordinator, target_chapters)
            
            if not structure_result:
                logger.error("❌ 小说结构生成失败: 返回结果为None")
                raise Exception("小说结构生成失败: 返回结果为None")
            elif "error" in structure_result:
                logger.error(f"❌ 小说结构生成失败: {structure_result.get('error', '未知错误')}")
                raise Exception(f"小说结构生成失败: {structure_result.get('error', '未知错误')}")
            
            logger.info(f"✅ 小说结构生成成功: {structure_result}")
            
            # 检查是否生成了章节
            db.refresh(novel)
            total_chapters = self._count_chapters(novel)
            logger.info(f"📊 结构生成后，总章节数: {total_chapters}")
            
            if total_chapters == 0:
                logger.warning("⚠️ 警告: 结构生成后没有章节，尝试手动创建章节...")
                # 手动创建章节
                await self._create_initial_chapters(db, novel, target_chapters, coordinator)
                db.refresh(novel)
                total_chapters = self._count_chapters(novel)
                logger.info(f"📊 手动创建后，总章节数: {total_chapters}")
            
            # 开始生成章节内容
            logger.info("✍️ 开始生成章节内容...")
            chapter_stats = await self._generate_chapters_with_coordinator(db, novel, coordinator, target_chapters, auto_create_content, progress_callback)

            # 生成导出文件
            logger.info("📄 生成TXT文件...")
            txt_content = await self._generate_txt_export(db, novel)

            # 完成任务
            final_chapter_count = self._count_chapters(novel)
            logger.info(f"🎉 小说生成完成！总章节数: {final_chapter_count}")
            self._update_progress(progress_callback, 100, "小说生成完成！", {
                "current_chapter": final_chapter_count,
                "total_chapters": final_chapter_count,
                "novel_title": novel.title,
                "novel_id": novel.id,
                "completion_status": "success",
                "total_elapsed_time": chapter_stats.get("total_time", 0),
                "average_time_per_chapter": chapter_stats.get("average_time_per_chapter", 0)
            })
            
            logger.info(f"🎊 小说 '{novel.title}' 生成完成，共 {final_chapter_count} 章")
            
            return {
                "success": True,
                "novel_id": novel.id,
                "novel_title": novel.title,
                "total_chapters": final_chapter_count,
                "txt_content": txt_content,
                "chapter_stats": chapter_stats
            }
            
            # 确保TXT内容被正确返回
            result = {
                "success": True,
                "novel_id": novel.id,
                "novel_title": novel.title,
                "total_chapters": self._count_chapters(novel),
                "txt_content": txt_content,
                "message": "小说生成完成",
                "chapter_stats": chapter_stats
            }
            
            logger.info(f"返回结果包含TXT内容: {len(txt_content) if txt_content else 0} 字符")
            return result
            
        except Exception as e:
            logger.error(f"自动生成小说失败: {str(e)}", exc_info=True)
            
            # 如果小说已经创建，尝试删除它以避免留下不完整的数据
            if novel:
                try:
                    db.delete(novel)
                    db.commit()
                    logger.info(f"已清理不完整的小说数据: {novel.title}")
                except Exception as cleanup_error:
                    logger.error(f"清理不完整小说数据失败: {cleanup_error}")
                    db.rollback()
            else:
                db.rollback()
            
            # 根据错误类型返回更具体的错误信息
            error_message = str(e)
            if "API密钥错误" in error_message or "Invalid API key" in error_message or "incorrect_api_key" in error_message.lower() or "unauthorized" in error_message.lower():
                error_message = "API密钥错误，请检查配置"
            elif "API余额不足" in error_message or "Insufficient API credits" in error_message or "more credits" in error_message.lower():
                error_message = "API余额不足，请充值后重试"
            elif "API权限不足" in error_message or "Access denied" in error_message or "forbidden" in error_message.lower():
                error_message = "API权限不足，请检查配置"
            elif "rate limit" in error_message.lower() or "429" in error_message:
                error_message = "API速率限制，请稍后重试"
            elif "timeout" in error_message.lower():
                error_message = "请求超时，请检查网络连接后重试"
            
            return {
                "success": False,
                "error": error_message,
                "message": "小说生成失败",
                "partial_novel_id": novel.id if novel else None
            }
    
    async def _generate_novel_config(self, db: Session, idea: str) -> Dict[str, Any]:
        """基于想法生成小说配置"""
        logger.info("开始生成小说配置")

        # 创建ConfigArchitectAgent会话
        config_session = self._create_agent_session(db, 0, "config_architect", "initialization", {"idea": idea})
        
        try:
            # 使用默认配置作为基础
            default_config = {
                "novel_config": {
                    "basic_settings": {
                        "title": "未命名小说",
                        "total_word_count": 1000000,
                        "chapter_word_count": 3000,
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
        
            # 使用ConfigArchitectAgent生成配置，强制JSON格式
            command = f"""
请根据以下想法生成完整的小说配置JSON：

想法：{idea}

要求：
1. 根据想法确定小说的标题、主题、类型
2. 构建合适的世界观和背景设定
3. 设计主要角色和冲突
4. 确定写作风格和叙述视角
5. 必须返回有效的JSON格式

请严格按照以下JSON结构返回配置，不要包含任何其他文本：
{{
  "novel_config": {{
    "basic_settings": {{
      "title": "小说标题",
      "total_word_count": 1000000,
      "genre": "小说类型",
      "theme": "主题",
      "style": "写作风格"
    }},
    "world_building": {{
      "setting": "世界观设定",
      "time_period": "时代背景",
      "location": "主要地点"
    }},
    "characters": {{
      "protagonist": {{
        "name": "主角姓名",
        "description": "主角描述"
      }}
    }},
    "plot_structure": {{
      "main_conflict": "主要冲突",
      "resolution": "解决方案"
    }}
  }}
}}
"""
            
            # 使用JSON模式强制返回有效JSON
            start_time = time.time()
            response = self.llm_service.generate_text(
                prompt=command,
                task_type=TaskType.CREATIVE_WRITING,
                response_format={"type": "json_object"}
            )
            execution_time = int((time.time() - start_time) * 1000)
            
            # 检查响应是否包含错误信息
            if "Error:" in response:
                logger.error(f"配置生成失败: {response}")
                # 检查是否是认证错误
                if "Invalid API key" in response or "incorrect_api_key" in response.lower() or "unauthorized" in response.lower():
                    raise Exception(f"API密钥错误，请检查配置: {response}")
                # 检查是否是余额不足错误
                elif "Insufficient API credits" in response or "more credits" in response.lower():
                    raise Exception(f"API余额不足，请充值后重试: {response}")
                # 检查是否是权限错误
                elif "Access denied" in response or "forbidden" in response.lower():
                    raise Exception(f"API权限不足，请检查配置: {response}")
                # 检查是否是速率限制错误
                elif "rate limit" in response.lower():
                    raise Exception(f"API速率限制，请稍后重试: {response}")
                else:
                    raise Exception(f"配置生成失败: {response}")
            
            try:
                # 直接解析JSON响应（因为使用了JSON模式）
                config = json.loads(response)
                logger.info("小说配置生成成功")

                # 完成ConfigArchitectAgent会话
                if config_session:
                    self._complete_agent_session(db, "config_architect", "initialization",
                                               {"novel_config": config}, execution_time)

                return config
            except json.JSONDecodeError as e:
                logger.error(f"JSON解析失败: {e}")
                logger.error(f"原始响应: {response[:500]}...")  # 显示前500个字符用于调试
                raise Exception(f"配置JSON格式错误，无法继续生成小说: {e}")
            except Exception as e:
                logger.error(f"解析配置失败: {e}")
                raise Exception(f"配置解析失败，无法继续生成小说: {e}")
                
        except Exception as e:
            logger.error(f"生成小说配置时发生错误: {e}")
            # 如果是认证错误，立即终止
            if "API密钥错误" in str(e) or "Invalid API key" in str(e) or "incorrect_api_key" in str(e).lower() or "unauthorized" in str(e).lower():
                raise Exception(f"API密钥错误，请检查配置: {e}")
            # 如果是余额不足错误，立即终止
            elif "API余额不足" in str(e) or "Insufficient API credits" in str(e) or "more credits" in str(e).lower():
                raise Exception(f"API余额不足，请充值后重试: {e}")
            # 如果是权限错误，立即终止
            elif "API权限不足" in str(e) or "Access denied" in str(e) or "forbidden" in str(e).lower():
                raise Exception(f"API权限不足，请检查配置: {e}")
            # 如果是API限制错误，抛出异常终止流程
            elif "rate limit" in str(e).lower() or "429" in str(e):
                raise Exception(f"API速率限制，请稍后重试: {e}")
            # 其他错误使用默认配置
            logger.warning("使用默认配置继续")
            return default_config
    
    async def _create_novel_from_config(self, db: Session, config: Dict[str, Any], title: Optional[str] = None) -> Novel:
        """根据配置创建小说"""
        logger.info("开始创建小说")
        
        # 从配置中提取基本信息
        basic_settings = config.get("novel_config", {}).get("basic_settings", {})
        # 优先使用传入的title，否则使用配置中的title
        novel_title = title if title else basic_settings.get("title", "未命名小说")
        central_theme = basic_settings.get("central_theme", "未知主题")
        
        # 创建小说数据
        novel_data = NovelCreate(
            title=novel_title,
            high_level_concept=central_theme,
            config=config
        )
        
        # 创建小说
        novel = create_novel(db, novel_data)
        
        # 启动小说（生成初始卷和情节段）
        # 暂时跳过复杂的启动逻辑，直接返回创建的小说
        db.commit()
        db.refresh(novel)
        
        logger.info(f"小说 '{novel_title}' 创建成功")
        return novel
    
    async def _generate_novel_structure(self, db: Session, novel: Novel, target_chapters: int):
        """生成小说结构"""
        logger.info(f"开始生成小说结构，目标章节数: {target_chapters}")
        
        # 使用目标章节数直接生成结构
        result = await self.structure_service.auto_generate_structure_by_chapters(
            db, 
            novel.id, 
            target_chapters,
            force_regenerate=True
        )
        
        if "error" in result:
            raise Exception(f"结构生成失败: {result['error']}")
        
        logger.info(f"小说结构生成完成，实际章节数: {result.get('actual_chapters', target_chapters)}")
    
    async def _generate_all_chapters(
        self, 
        db: Session, 
        novel: Novel, 
        auto_create_content: bool,
        progress_callback: Optional[Callable] = None
    ):
        """生成所有章节"""
        logger.info("开始生成所有章节")
        
        # 重新获取小说数据
        db.refresh(novel)
        
        total_chapters = self._count_chapters(novel)
        current_chapter = 0
        
        # 时间统计
        chapter_times = []  # 记录每个章节的生成时间
        chapter_completion_times = []  # 记录每个章节的完成时间点
        total_start_time = time.time()
        
        for volume in novel.volumes:
            for arc in volume.arcs:
                for chapter in arc.chapters:
                    current_chapter += 1
                    chapter_start_time = time.time()
                    
                    # 计算预估剩余时间
                    avg_time_per_chapter = 0
                    if len(chapter_times) > 0:
                        # 使用最近3章的平均时间
                        recent_times = chapter_times[-3:]
                        avg_time_per_chapter = sum(recent_times) / len(recent_times)
                    
                    remaining_chapters = total_chapters - current_chapter + 1
                    estimated_remaining_minutes = int((remaining_chapters * avg_time_per_chapter) / 60) if avg_time_per_chapter > 0 else 0
                    
                    # 更新进度
                    progress_msg = f"正在生成第{current_chapter}/{total_chapters}章: {chapter.title}"
                    if estimated_remaining_minutes > 0:
                        progress_msg += f" (预计还需 {estimated_remaining_minutes} 分钟)"
                    
                    # 准备统计信息 - 在章节开始前不包含完成时间
                    progress_stats = {
                        "current_chapter": current_chapter,
                        "total_chapters": total_chapters,
                        "estimated_remaining_minutes": estimated_remaining_minutes,
                        "avg_time_per_chapter": avg_time_per_chapter,
                        "recent_chapter_times": chapter_times[-3:] if len(chapter_times) >= 3 else chapter_times,
                        "chapter_completion_times": chapter_completion_times[-3:] if len(chapter_completion_times) >= 3 else chapter_completion_times,
                        "total_elapsed_time": time.time() - total_start_time
                    }
                    
                    self._update_progress(progress_callback, 5, progress_msg, progress_stats)
                    
                    # 生成章纲（如果没有）
                    if not chapter.summary or len(chapter.summary.strip()) < 10:
                        logger.info(f"为章节 {chapter.id} 生成章纲")
                        
                        # 直接更新现有章节的摘要，而不是创建新章节
                        from ..core.agents.content import ContentAgent
                        content_agent = ContentAgent(self.llm_service)
                        novel_config = arc.volume.novel.config or {}
                        
                        # 获取章节上下文
                        context = self._get_chapter_context(db, chapter)
                        
                        # 生成章纲
                        raw_response = content_agent.execute_outline_only(
                            summary=f"为第{current_chapter}章生成独特的章节大纲，确保与前面章节不同",
                            context=context,
                            language=novel_config.get("language", "Chinese"),
                            existing_title=f"第{current_chapter}章"
                        )
                        
                        # 使用安全的JSON解析
                        from ..utils.json_utils import safe_extract_json_with_fallback
                        fallback_data = {
                            'title': f"第{current_chapter}章",
                            'summary': f"第{current_chapter}章的故事发展"
                        }
                        generated_data = safe_extract_json_with_fallback(raw_response, fallback_data)
                        
                        # 更新章节标题和摘要
                        chapter.title = generated_data.get('title', fallback_data['title'])
                        chapter.summary = generated_data.get('summary', fallback_data['summary'])
                        db.commit()
                        db.refresh(chapter)
                    
                    # 生成正文（如果需要）
                    if auto_create_content and (not chapter.content or len(chapter.content.strip()) < 10):
                        logger.info(f"为章节 {chapter.id} 生成正文")
                        
                        # 直接更新现有章节的内容
                        from ..core.agents.content import ContentAgent
                        content_agent = ContentAgent(self.llm_service)
                        novel_config = arc.volume.novel.config or {}
                        
                        # 获取章节上下文
                        context = self._get_chapter_context(db, chapter)
                        
                        # 生成正文
                        raw_response = content_agent.execute_content_only(
                            summary=chapter.summary,
                            context=context,
                            language=novel_config.get("language", "Chinese"),
                            word_count_min=1000,
                            word_count_max=10000,
                            title=chapter.title
                        )
                        
                        # 使用安全的JSON解析
                        from ..utils.json_utils import safe_extract_json_with_fallback
                        fallback_data = {
                            'content': f"第{current_chapter}章的具体内容"
                        }
                        generated_data = safe_extract_json_with_fallback(raw_response, fallback_data)
                        
                        # 更新章节内容
                        chapter.content = generated_data.get('content', fallback_data['content'])
                        db.commit()
                        db.refresh(chapter)
                    
                    # 记录章节生成时间
                    chapter_time = time.time() - chapter_start_time
                    chapter_times.append(chapter_time)
                    
                    # 记录章节完成时间点（相对于总开始时间）
                    completion_time = time.time() - total_start_time
                    chapter_completion_times.append({
                        "chapter_number": current_chapter,
                        "completion_time": completion_time,
                        "chapter_title": chapter.title
                    })
                    
                    logger.info(f"章节 {current_chapter} 生成完成，耗时 {chapter_time:.2f} 秒")
                    
                    # 章节完成后更新进度（包含完成时间信息）
                    progress_msg_completed = f"第{current_chapter}章《{chapter.title}》生成完成"
                    progress_stats_completed = {
                        "current_chapter": current_chapter,
                        "total_chapters": total_chapters,
                        "estimated_remaining_minutes": estimated_remaining_minutes,
                        "avg_time_per_chapter": sum(chapter_times) / len(chapter_times) if chapter_times else 0,
                        "recent_chapter_times": chapter_times[-3:] if len(chapter_times) >= 3 else chapter_times,
                        "chapter_completion_times": chapter_completion_times[-3:] if len(chapter_completion_times) >= 3 else chapter_completion_times,
                        "total_elapsed_time": time.time() - total_start_time
                    }
                    
                    self._update_progress(progress_callback, 5, progress_msg_completed, progress_stats_completed)
                    
                    # 短暂延迟避免API限制
                    await asyncio.sleep(0.5)
        
        total_time = time.time() - total_start_time
        logger.info(f"所有章节生成完成，总耗时 {total_time:.2f} 秒，平均每章 {total_time/total_chapters:.2f} 秒")
        
        # 返回时间统计信息
        return {
            "total_time": total_time,
            "average_time_per_chapter": total_time / total_chapters if total_chapters > 0 else 0,
            "chapter_times": chapter_times,
            "chapter_completion_times": chapter_completion_times
        }
    
    async def _generate_txt_export(self, db: Session, novel: Novel) -> str:
        """生成TXT导出内容"""
        logger.info("开始生成TXT导出")
        
        # 重新获取最新数据
        db.refresh(novel)
        
        # 构建完整文本
        txt_content = f"小说标题: {novel.title}\n\n"
        txt_content += f"简介: {novel.high_level_concept}\n\n"
        txt_content += "=" * 50 + "\n\n"
        
        chapter_count = 0
        for volume in novel.volumes:
            txt_content += f"【{volume.title}】\n\n"
            
            for arc in volume.arcs:
                for chapter in arc.chapters:
                    chapter_count += 1
                    txt_content += f"第{chapter_count}章: {chapter.title}\n\n"
                    
                    if chapter.content and chapter.content.strip():
                        txt_content += f"{chapter.content}\n\n"
                    else:
                        txt_content += f"[章节内容待生成]\n\n"
                    
                    txt_content += "-" * 40 + "\n\n"
        
        logger.info("TXT导出生成完成")
        return txt_content
    
    def _count_chapters(self, novel: Novel) -> int:
        """计算章节总数"""
        return sum(
            len(arc.chapters)
            for volume in novel.volumes
            for arc in volume.arcs
        )
    
    def _get_chapter_context(self, db: Session, chapter) -> str:
        """获取章节的上下文信息"""
        arc = chapter.arc
        novel = arc.volume.novel
        
        # 获取所有章节
        all_chapters = [
            ch for volume in novel.volumes
            for arc_item in volume.arcs
            for ch in arc_item.chapters
        ]
        
        # 按ID排序确保顺序
        all_chapters.sort(key=lambda x: x.id)
        
        # 找到当前章节的位置
        current_index = -1
        for i, ch in enumerate(all_chapters):
            if ch.id == chapter.id:
                current_index = i
                break
        
        context_parts = []
        
        # 1. 小说基本信息
        context_parts.append(f"小说标题: {novel.title}")
        context_parts.append(f"核心概念: {novel.high_level_concept}")
        
        # 2. 当前卷和情节段信息
        context_parts.append(f"当前卷: {arc.volume.title}")
        context_parts.append(f"当前情节段: {arc.title}")
        if arc.summary:
            context_parts.append(f"情节段摘要: {arc.summary}")
        
        # 3. 前面章节的信息
        if current_index > 0:
            context_parts.append("\n=== 前面章节回顾 ===")
            # 获取前面2-3个章节
            start_idx = max(0, current_index - 3)
            recent_chapters = all_chapters[start_idx:current_index]
            
            for i, ch in enumerate(recent_chapters):
                # 使用章节在全书中的实际位置
                chapter_number = start_idx + i + 1
                context_parts.append(f"第{chapter_number}章《{ch.title}》:")
                if ch.summary:
                    context_parts.append(f"  摘要: {ch.summary}")
                if ch.content:
                    # 获取章节内容的结尾部分
                    content_end = ch.content[-200:] if len(ch.content) > 200 else ch.content
                    context_parts.append(f"  结尾: {content_end}")
        
        # 4. 当前章节的位置信息
        context_parts.append(f"\n=== 当前章节信息 ===")
        context_parts.append(f"这是第{current_index + 1}章：《{chapter.title}》")
        context_parts.append(f"在情节段《{arc.title}》中")
        
        # 5. 确保章节内容的唯一性
        context_parts.append(f"\n=== 创作要求 ===")
        context_parts.append(f"请确保本章节的内容独特且不重复前面章节的情节")
        context_parts.append(f"本章节应该推进故事情节，深化角色发展")
        
        return "\n".join(context_parts)
    
    async def _generate_novel_structure_with_coordinator(self, db: Session, novel: Novel, coordinator, target_chapters: int):
        """使用智能体协调器生成小说结构"""
        logger.info(f"使用智能体协调器生成小说结构，目标章节数: {target_chapters}")
        
        try:
            # 使用协调器的auto_create_novel_section方法来批量创建结构
            # 获取小说概念
            concept = novel.high_level_concept or "继续故事发展"
            result = await coordinator.auto_create_novel_section(db, novel.id, concept, target_chapters)
            
            if result and len(result.get("chapters", [])) > 0:
                logger.info(f"小说结构生成完成，创建了 {len(result['chapters'])} 个章节")
                return {"success": True, "actual_chapters": len(result["chapters"])}
            else:
                return {"error": "结构生成失败，没有创建任何章节"}
                
        except Exception as e:
            logger.error(f"使用协调器生成结构失败: {e}")
            # 回退到原有方法
            return await self._generate_novel_structure(db, novel, target_chapters)
    
    async def _generate_chapters_with_coordinator(
        self, 
        db: Session, 
        novel: Novel, 
        coordinator : AgentCoordinator,
        target_chapters: int,
        auto_create_content: bool,
        progress_callback: Optional[Callable] = None
    ):
        """使用智能体协调器生成章节"""
        logger.info("使用智能体协调器生成章节")
        
        try:
            # 重新获取小说数据
            db.refresh(novel)
            
            total_chapters = self._count_chapters(novel)
            current_chapter = 0
            
            # 时间统计
            chapter_times = []
            chapter_completion_times = []
            total_start_time = time.time()
            
            for volume in novel.volumes:
                for arc in volume.arcs:
                    for chapter in arc.chapters:
                        current_chapter += 1
                        chapter_start_time = time.time()
                        
                        # 更新进度 - 显示章节进度
                        progress_msg = f"正在生成第{current_chapter}/{total_chapters}章: {chapter.title}"
                        self._update_progress(progress_callback, current_chapter, progress_msg, {
                            "current_chapter": current_chapter,
                            "total_chapters": total_chapters,
                            "chapter_title": chapter.title
                        })
                        
                        try:
                            # 使用流水线模式创建章节
                            result = await coordinator.create_chapter_with_pipeline(
                                chapter, 
                                novel,
                                language=novel.config.get("language", "Chinese") if novel.config else "Chinese",
                                word_count_min=novel.config.get("word_count_min", 1000) if novel.config else 1000,
                                word_count_max=novel.config.get("word_count_max", 3000) if novel.config else 3000
                            )

                            if result.get("status") == "success":
                                # 更新章节数据
                                updated_chapter = result.get("chapter")
                                if updated_chapter:
                                    chapter.title = updated_chapter.get("title", chapter.title)
                                    chapter.summary = updated_chapter.get("summary", chapter.summary)
                                    if auto_create_content:
                                        chapter.content = updated_chapter.get("content", chapter.content)
                                    
                                    db.commit()
                                    db.refresh(chapter)
                            else:
                                logger.warning(f"协调器生成章节失败，使用传统方法: {result.get('message')}")
                                # 回退到传统方法
                                await self._generate_single_chapter_traditional(db, chapter, current_chapter, auto_create_content)
                                
                        except Exception as e:
                            logger.error(f"协调器生成章节 {current_chapter} 失败: {e}")
                            # 回退到传统方法
                            await self._generate_single_chapter_traditional(db, chapter, current_chapter, auto_create_content)
                        
                        # 记录时间统计
                        chapter_time = time.time() - chapter_start_time
                        chapter_times.append(chapter_time)
                        
                        completion_time = time.time() - total_start_time
                        chapter_completion_times.append({
                            "chapter_number": current_chapter,
                            "completion_time": completion_time,
                            "chapter_title": chapter.title
                        })
                        
                        logger.info(f"章节 {current_chapter} 生成完成，耗时 {chapter_time:.2f} 秒")
                        
                        # 延迟避免API速率限制（Moonshot每分钟3次请求）
                        logger.info("等待25秒以避免API速率限制...")
                        await asyncio.sleep(25)
            
            total_time = time.time() - total_start_time
            logger.info(f"所有章节生成完成，总耗时 {total_time:.2f} 秒")
            
            return {
                "total_time": total_time,
                "average_time_per_chapter": total_time / total_chapters if total_chapters > 0 else 0,
                "chapter_times": chapter_times,
                "chapter_completion_times": chapter_completion_times
            }
            
        except Exception as e:
            logger.error(f"使用协调器生成章节失败: {e}")
            # 完全回退到传统方法
            return await self._generate_all_chapters(db, novel, auto_create_content, progress_callback)
    
    async def _generate_single_chapter_traditional(self, db: Session, chapter, chapter_number: int, auto_create_content: bool):
        """使用传统方法生成单个章节"""
        # 生成章纲（如果没有）
        if not chapter.summary or len(chapter.summary.strip()) < 10:
            from ..core.agents.content import ContentAgent
            content_agent = ContentAgent(self.llm_service)
            novel_config = chapter.arc.volume.novel.config or {}
            
            context = self._get_chapter_context(db, chapter)
            
            raw_response = content_agent.execute_outline_only(
                summary=f"为第{chapter_number}章生成独特的章节大纲",
                context=context,
                language=novel_config.get("language", "Chinese"),
                existing_title=f"第{chapter_number}章"
            )
            
            from ..utils.json_utils import safe_extract_json_with_fallback
            fallback_data = {
                'title': f"第{chapter_number}章",
                'summary': f"第{chapter_number}章的故事发展"
            }
            generated_data = safe_extract_json_with_fallback(raw_response, fallback_data)
            
            chapter.title = generated_data.get('title', fallback_data['title'])
            chapter.summary = generated_data.get('summary', fallback_data['summary'])
            db.commit()
            db.refresh(chapter)
        
        # 生成正文（如果需要）
        if auto_create_content and (not chapter.content or len(chapter.content.strip()) < 10):
            from ..core.agents.content import ContentAgent
            content_agent = ContentAgent(self.llm_service)
            novel_config = chapter.arc.volume.novel.config or {}
            
            context = self._get_chapter_context(db, chapter)
            
            raw_response = content_agent.execute_content_only(
                summary=chapter.summary,
                context=context,
                language=novel_config.get("language", "Chinese"),
                word_count_min=1000,
                word_count_max=10000,
                title=chapter.title
            )
            
            from ..utils.json_utils import safe_extract_json_with_fallback
            fallback_data = {
                'content': f"第{chapter_number}章的具体内容"
            }
            generated_data = safe_extract_json_with_fallback(raw_response, fallback_data)
            
            chapter.content = generated_data.get('content', fallback_data['content'])
            db.commit()
            db.refresh(chapter)

    def _get_chapter_context(self, db: Session, chapter):
        """获取章节上下文"""
        novel = chapter.arc.volume.novel
        all_chapters = [
            ch for volume in novel.volumes 
            for arc in volume.arcs 
            for ch in arc.chapters
        ]
        
        context_parts = []
        context_parts.append(f"小说标题: {novel.title}")
        context_parts.append(f"核心概念: {novel.high_level_concept}")
        context_parts.append(f"当前卷: {chapter.arc.volume.title}")
        context_parts.append(f"当前情节段: {chapter.arc.title}")
        
        if chapter.arc.summary:
            context_parts.append(f"情节段摘要: {chapter.arc.summary}")
        
        # 获取前面的章节信息
        chapter_index = all_chapters.index(chapter) if chapter in all_chapters else len(all_chapters)
        if chapter_index > 0:
            context_parts.append("\n=== 前面章节回顾 ===")
            recent_chapters = all_chapters[max(0, chapter_index-3):chapter_index]
            for i, ch in enumerate(recent_chapters):
                chapter_num = chapter_index - len(recent_chapters) + i + 1
                context_parts.append(f"第{chapter_num}章《{ch.title}》: {ch.summary or '无摘要'}")
        
        return "\n".join(context_parts)

    def _update_progress(self, callback: Optional[callable], step: int, message: str, stats: Optional[dict] = None):
        """更新进度"""
        if callback:
            try:
                callback(step, message, stats)
            except Exception as e:
                logger.error(f"进度回调失败: {e}")
        logger.info(f"步骤 {step}: {message}")
        if stats:
            logger.info(f"Progress stats: {stats}")

    def _create_agent_session(self, db: Session, novel_id: int, agent_type: str, session_type: str = "chapter_creation", input_data: dict = None):
        """创建智能体会话记录"""
        try:
            from ..services.agent_data_service import AgentDataService
            agent_data_service = AgentDataService(db)

            session = agent_data_service.create_agent_session(
                novel_id=novel_id,
                session_type=session_type,
                agent_type=agent_type,
                input_data=input_data
            )

            # 存储会话ID以便后续更新
            session_key = f"{agent_type}_{session_type}"
            self.agent_sessions[session_key] = session.id

            logger.info(f"Created agent session: {agent_type} for novel {novel_id}")
            return session

        except Exception as e:
            logger.warning(f"Failed to create agent session: {e}")
            return None

    def _complete_agent_session(self, db: Session, agent_type: str, session_type: str = "chapter_creation", output_data: dict = None, execution_time: int = None, error_message: str = None):
        """完成智能体会话记录"""
        try:
            session_key = f"{agent_type}_{session_type}"
            session_id = self.agent_sessions.get(session_key)

            if not session_id:
                logger.warning(f"No session found for {session_key}")
                return None

            from ..services.agent_data_service import AgentDataService
            agent_data_service = AgentDataService(db)

            session = agent_data_service.complete_agent_session(
                session_id=session_id,
                output_data=output_data,
                execution_time=execution_time,
                error_message=error_message
            )

            logger.info(f"Completed agent session: {agent_type} with status {session.status}")
            return session

        except Exception as e:
            logger.warning(f"Failed to complete agent session: {e}")
            return None
    
    async def _create_initial_chapters(self, db: Session, novel: Novel, target_chapters: int, coordinator):
        """手动创建初始章节"""
        logger.info(f"🔧 开始手动创建 {target_chapters} 个初始章节...")
        
        try:
            # 确保小说有卷和弧线
            if not novel.volumes:
                logger.info("📚 创建第一个卷...")
                from ..crud.novel import create_volume
                volume = create_volume(db, novel.id, "第一卷")
                db.commit()
                db.refresh(novel)
            
            if not novel.volumes[0].arcs:
                logger.info("📖 创建第一个情节弧线...")
                from ..crud.novel import create_arc
                arc = create_arc(db, novel.volumes[0].id, "第一个情节弧线")
                db.commit()
                db.refresh(novel)
            
            # 创建章节
            from ..crud.novel import create_chapter
            arc = novel.volumes[0].arcs[0]
            
            for i in range(target_chapters):
                chapter_number = i + 1
                logger.info(f"📝 创建第 {chapter_number} 章...")
                
                # 创建章节
                chapter = create_chapter(
                    db, 
                    arc.id, 
                    f"第{chapter_number}章", 
                    f"第{chapter_number}章的故事发展"
                )
                
                # 使用协调器生成章节内容
                try:
                    result = await coordinator.create_chapter_with_pipeline(
                        chapter, 
                        novel,
                        language=novel.config.get("language", "Chinese") if novel.config else "Chinese",
                        word_count_min=novel.config.get("word_count_min", 1000) if novel.config else 1000,
                        word_count_max=novel.config.get("word_count_max", 3000) if novel.config else 3000
                    )
                    
                    if result.get("status") == "success":
                        updated_chapter = result.get("chapter")
                        if updated_chapter:
                            chapter.title = updated_chapter.get("title", chapter.title)
                            chapter.summary = updated_chapter.get("summary", chapter.summary)
                            chapter.content = updated_chapter.get("content", chapter.content)
                    
                    db.commit()
                    db.refresh(chapter)
                    logger.info(f"✅ 第 {chapter_number} 章创建成功")
                    
                except Exception as e:
                    logger.error(f"❌ 第 {chapter_number} 章生成失败: {e}")
                    # 继续创建下一章
                    continue
                
                # 延迟避免API限制
                if i < target_chapters - 1:
                    logger.info("⏳ 等待5秒避免API限制...")
                    await asyncio.sleep(5)
            
            logger.info(f"🎉 手动创建完成，共创建 {target_chapters} 章")
            
        except Exception as e:
            logger.error(f"❌ 手动创建章节失败: {e}")
            raise 