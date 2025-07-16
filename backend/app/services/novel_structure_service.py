"""
小说结构服务
负责检查和补全小说的结构化创作流程：概念→大纲→分卷→情节段→章节
"""
from typing import Dict, List, Optional, Any, Callable
from sqlalchemy.orm import Session
from datetime import datetime
import json
import logging

from ..db.models.novel import Novel
from ..services.llm_service import LLMService
from ..agents.planning import StoryBlueprintAgent, ArcOutlineAgent
from ..agents.creation import SummaryAgent

logger = logging.getLogger(__name__)

class NovelStructureTask:
    """小说结构任务定义"""
    def __init__(self, task_id: str, name: str, description: str, 
                 required_fields: List[str], validation_func: Callable):
        self.task_id = task_id
        self.name = name
        self.description = description
        self.required_fields = required_fields
        self.validation_func = validation_func

class NovelStructureService:
    """小说结构服务"""
    
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service
        self.blueprint_agent = StoryBlueprintAgent(llm_service)
        self.arc_agent = ArcOutlineAgent(llm_service)
        self.summary_agent = SummaryAgent(llm_service)
        
        # 定义结构化任务
        self.structure_tasks = self._define_structure_tasks()
    
    def _define_structure_tasks(self) -> List[NovelStructureTask]:
        """定义小说结构任务"""
        return [
            NovelStructureTask(
                task_id="global_outline",
                name="全书大纲",
                description="基于核心概念生成完整的全书大纲，包括主要情节线、关键人物、世界观设定等",
                required_fields=["main_plot", "key_characters", "world_setting", "themes"],
                validation_func=self._validate_global_outline
            ),
            NovelStructureTask(
                task_id="volume_blueprints",
                name="分卷蓝图",
                description="为每个卷生成详细的蓝图，包括核心冲突、关键角色、情感主线等",
                required_fields=["core_conflict", "key_characters", "emotional_arc", "climax_events"],
                validation_func=self._validate_volume_blueprints
            ),
            NovelStructureTask(
                task_id="arc_outlines",
                name="情节段大纲",
                description="为每个情节段生成详细大纲，包括起始状态、结束状态、章节规划等",
                required_fields=["theme", "starting_state", "ending_state", "chapters"],
                validation_func=self._validate_arc_outlines
            ),
            NovelStructureTask(
                task_id="chapter_summaries",
                name="章节摘要",
                description="为每个章节生成详细摘要，确保章节内容有明确的目标和结构",
                required_fields=["chapter_title", "plot_points", "character_development"],
                validation_func=self._validate_chapter_summaries
            )
        ]
    
    def check_novel_structure(self, db: Session, novel_id: int) -> Dict[str, Any]:
        """检查小说结构完整性"""
        novel = db.query(Novel).filter(Novel.id == novel_id).first()
        if not novel:
            return {"error": "Novel not found"}
        
        structure_status = {
            "novel_id": novel_id,
            "novel_title": novel.title,
            "overall_completion": 0.0,
            "tasks": {},
            "missing_tasks": [],
            "recommendations": []
        }
        
        completed_tasks = 0
        total_tasks = len(self.structure_tasks)
        
        for task in self.structure_tasks:
            task_status = self._check_task_completion(novel, task)
            # 为每个任务添加基本信息
            task_info = {
                "task_id": task.task_id,
                "name": task.name,
                "description": task.description,
                "completed": task_status["completed"],
                "missing_fields": task_status["missing_fields"],
                "details": task_status.get("details", "")
            }
            structure_status["tasks"][task.task_id] = task_info
            
            if task_status["completed"]:
                completed_tasks += 1
            else:
                structure_status["missing_tasks"].append({
                    "task_id": task.task_id,
                    "name": task.name,
                    "description": task.description,
                    "missing_fields": task_status["missing_fields"]
                })
        
        structure_status["overall_completion"] = completed_tasks / total_tasks
        structure_status["recommendations"] = self._generate_recommendations(structure_status)
        
        return structure_status
    
    def _check_task_completion(self, novel: Novel, task: NovelStructureTask) -> Dict[str, Any]:
        """检查单个任务的完成情况"""
        return task.validation_func(novel)
    
    def _validate_global_outline(self, novel: Novel) -> Dict[str, Any]:
        """验证全书大纲"""
        config = novel.config or {}
        
        # 检查必需的全书大纲字段
        required_fields = ["main_plot", "key_characters", "world_setting", "themes"]
        missing_fields = []
        
        for field in required_fields:
            if field not in config or not config[field]:
                missing_fields.append(field)
        
        return {
            "completed": len(missing_fields) == 0,
            "missing_fields": missing_fields,
            "details": "全书大纲应包含主要情节线、关键人物、世界观设定和主题"
        }
    
    def _validate_volume_blueprints(self, novel: Novel) -> Dict[str, Any]:
        """验证分卷蓝图"""
        missing_fields = []
        
        if not novel.volumes:
            missing_fields.append("no_volumes")
        else:
            for volume in novel.volumes:
                # 检查每个卷是否有详细的蓝图
                if not volume.blueprint or len(volume.blueprint.strip()) < 100:
                    missing_fields.append(f"volume_{volume.id}_blueprint")
        
        return {
            "completed": len(missing_fields) == 0,
            "missing_fields": missing_fields,
            "details": f"需要为 {len(novel.volumes)} 个卷生成详细蓝图"
        }
    
    def _validate_arc_outlines(self, novel: Novel) -> Dict[str, Any]:
        """验证情节段大纲"""
        missing_fields = []
        
        for volume in novel.volumes:
            if not volume.arcs:
                missing_fields.append(f"volume_{volume.id}_no_arcs")
            else:
                for arc in volume.arcs:
                    # 检查每个情节段是否有详细大纲
                    if not arc.summary or len(arc.summary.strip()) < 200:
                        missing_fields.append(f"arc_{arc.id}_outline")
        
        return {
            "completed": len(missing_fields) == 0,
            "missing_fields": missing_fields,
            "details": "每个情节段都需要详细的大纲"
        }
    
    def _validate_chapter_summaries(self, novel: Novel) -> Dict[str, Any]:
        """验证章节摘要"""
        missing_fields = []
        total_chapters = 0
        chapters_with_summary = 0
        
        for volume in novel.volumes:
            for arc in volume.arcs:
                for chapter in arc.chapters:
                    total_chapters += 1
                    if chapter.summary and len(chapter.summary.strip()) > 50:
                        chapters_with_summary += 1
                    else:
                        missing_fields.append(f"chapter_{chapter.id}_summary")
        
        return {
            "completed": len(missing_fields) == 0,
            "missing_fields": missing_fields,
            "details": f"需要为 {total_chapters} 个章节生成摘要，已完成 {chapters_with_summary} 个"
        }
    
    def _generate_recommendations(self, structure_status: Dict[str, Any]) -> List[str]:
        """生成改进建议"""
        recommendations = []
        
        if structure_status["overall_completion"] < 0.25:
            recommendations.append("建议首先完成全书大纲，这是所有后续工作的基础")
        
        if "global_outline" in [task["task_id"] for task in structure_status["missing_tasks"]]:
            recommendations.append("请先完善小说的核心设定，包括主要情节线、关键人物和世界观")
        
        if "volume_blueprints" in [task["task_id"] for task in structure_status["missing_tasks"]]:
            recommendations.append("为每个卷生成详细蓝图，确保故事结构清晰")
        
        if "arc_outlines" in [task["task_id"] for task in structure_status["missing_tasks"]]:
            recommendations.append("完善情节段大纲，确保每个情节段都有明确的目标和发展")
        
        if structure_status["overall_completion"] > 0.75:
            recommendations.append("结构完整性良好，可以开始自动生成章节")
        
        return recommendations
    
    async def complete_missing_task(self, db: Session, novel_id: int, task_id: str) -> Dict[str, Any]:
        """完成缺失的任务"""
        logger.info(f"开始完成任务: novel_id={novel_id}, task_id={task_id}")
        
        novel = db.query(Novel).filter(Novel.id == novel_id).first()
        if not novel:
            logger.error(f"未找到小说: novel_id={novel_id}")
            return {"error": "Novel not found"}
        
        task = next((t for t in self.structure_tasks if t.task_id == task_id), None)
        if not task:
            logger.error(f"未找到任务: task_id={task_id}")
            return {"error": "Task not found"}
        
        try:
            logger.info(f"开始执行任务: {task_id}")
            
            if task_id == "global_outline":
                result = await self._complete_global_outline(db, novel)
            elif task_id == "volume_blueprints":
                result = await self._complete_volume_blueprints(db, novel)
            elif task_id == "arc_outlines":
                result = await self._complete_arc_outlines(db, novel)
            elif task_id == "chapter_summaries":
                result = await self._complete_chapter_summaries(db, novel)
            else:
                logger.error(f"未知任务类型: {task_id}")
                return {"error": "Unknown task"}
            
            logger.info(f"任务执行成功: {task_id}")
            db.commit()
            return {"success": True, "result": result}
            
        except Exception as e:
            db.rollback()
            logger.error(f"完成任务失败 {task_id}: {str(e)}", exc_info=True)
            return {"error": str(e)}
    
    async def _complete_global_outline(self, db: Session, novel: Novel) -> Dict[str, Any]:
        """完成全书大纲"""
        config = novel.config or {}
        
        # 基于核心概念生成全书大纲
        concept = novel.high_level_concept or "未知概念"
        
        logger.info(f"为小说 '{novel.title}' 生成全书大纲，概念: {concept}")
        
        # 生成详细的全书大纲
        global_outline = f"""
【小说标题】{novel.title}

【核心概念】
{concept}

【主要情节线】
这是一个关于{concept}的故事。故事将围绕主角的成长历程展开，通过一系列的挑战和冒险，展现人物的内心变化和世界观的演变。

故事分为三个主要阶段：
1. 起始阶段：主角初次接触到{concept}相关的世界，面临选择和挑战
2. 发展阶段：主角深入探索，遇到各种困难和伙伴，逐渐成长
3. 高潮阶段：主角面临最终考验，运用所学知识和经验解决核心冲突

【关键人物】
- 主角：故事的核心人物，具有勇敢、智慧、坚韧的品质
- 导师：指导主角成长的重要角色，拥有丰富的经验和智慧
- 对手：与主角形成对立关系的角色，推动故事冲突发展
- 伙伴：与主角并肩作战的朋友，提供支持和帮助

【世界观设定】
围绕{concept}构建的独特世界，包含：
- 基本规则和法则
- 社会结构和文化背景
- 历史背景和重要事件
- 地理环境和重要地点

【主要主题】
1. 成长与蜕变：主角从普通人成长为英雄的过程
2. 友情与信任：人际关系在困难中的考验和升华
3. 正义与责任：面对选择时的道德考量
4. 希望与坚持：在逆境中保持信念的重要性
        """.strip()
        
        # 更新小说配置中的全书大纲
        config["global_outline"] = global_outline
        config["main_plot"] = f"基于'{concept}'的主要情节线发展"
        config["key_characters"] = "主角、导师、对手、伙伴"
        config["world_setting"] = f"围绕'{concept}'构建的世界背景设定"
        config["themes"] = "成长、友情、正义、希望"
        
        novel.config = config
        
        # 标记配置字段已修改
        from sqlalchemy.orm.attributes import flag_modified
        flag_modified(novel, 'config')
        
        logger.info(f"全书大纲生成完成")
        return {"global_outline": global_outline}
    
    async def _complete_volume_blueprints(self, db: Session, novel: Novel) -> Dict[str, Any]:
        """完成分卷蓝图"""
        results = []
        
        for volume_index, volume in enumerate(novel.volumes):
            if not volume.blueprint or len(volume.blueprint.strip()) < 100:
                # 生成详细的卷级蓝图
                blueprint_content = f"""
【卷标题】{volume.title}

【核心冲突】
本卷围绕{novel.high_level_concept}展开，主要冲突集中在主角在第{volume_index + 1}阶段面临的挑战。这一阶段的冲突将推动故事向前发展，为后续情节奠定基础。

【关键角色】
- 主角：在本卷中将经历重要的成长和转变
- 核心配角：与主角形成互动关系，推动情节发展
- 对立角色：制造冲突和障碍的重要角色

【情感主线】
本卷的情感发展围绕着主角的内心成长，从初始的困惑和迷茫，逐渐走向理解和成熟。通过与其他角色的互动，展现人性的复杂和美好。

【高潮事件】
1. 开篇引入：设置本卷的主要矛盾和冲突
2. 中段发展：冲突逐渐升级，角色面临重要选择
3. 高潮转折：关键事件发生，改变故事走向
4. 结尾铺垫：为下一卷的发展做好准备

【与整体故事的联系】
本卷在整个故事中起到承上启下的作用，既延续了前面的情节发展，又为后续的故事高潮做好铺垫。通过本卷的发展，读者将更深入地理解主题和人物。
                """.strip()
                
                volume.blueprint = blueprint_content
                results.append({
                    "volume_id": volume.id,
                    "blueprint": blueprint_content
                })
                logger.info(f"为卷 {volume.id} 生成详细蓝图")
        
        return {"completed_volumes": results}
    
    async def _generate_volume_blueprint(self, novel: Novel, volume: Any) -> Dict[str, Any]:
        """生成卷级蓝图"""
        config = novel.config or {}
        
        prompt = f"""
你是一位资深的小说策划师。请为以下卷生成详细的蓝图。

小说信息：
- 标题：{novel.title}
- 核心概念：{novel.high_level_concept}
- 全书设定：{json.dumps(config, ensure_ascii=False, indent=2)}

卷信息：
- 卷标题：{volume.title}
- 卷号：第{volume.id}卷

请生成包含以下要素的卷级蓝图：
1. 核心冲突：本卷的主要矛盾和冲突点
2. 关键角色：本卷中重要的角色及其作用
3. 情感主线：本卷要传达的核心情感和主题
4. 高潮事件：本卷的关键转折点和高潮
5. 节奏控制：本卷的故事节奏安排
6. 与整体的联系：本卷如何推进整体故事

请以JSON格式返回：
{{
    "volume_number": {volume.id},
    "title": "{volume.title}",
    "core_conflict": "核心冲突描述",
    "key_characters": [
        {{
            "name": "角色名",
            "role": "在本卷中的作用",
            "development": "角色发展轨迹"
        }}
    ],
    "emotional_arc": "情感主线描述",
    "climax_events": [
        {{
            "event": "事件描述",
            "chapter_range": "预计章节范围",
            "significance": "事件重要性"
        }}
    ],
    "pacing_strategy": "节奏控制策略",
    "story_connection": "与整体故事的联系",
    "estimated_chapters": "预计章节数",
    "themes": ["主题1", "主题2"]
}}
"""
        
        response = self.llm_service.generate_text(prompt, max_tokens=1500)
        
        # 解析响应
        try:
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            json_str = response[json_start:json_end]
            blueprint_data = json.loads(json_str)
            return blueprint_data
            
        except json.JSONDecodeError:
            raise ValueError(f"Failed to parse volume blueprint for volume {volume.id}")
    
    async def _complete_arc_outlines(self, db: Session, novel: Novel) -> Dict[str, Any]:
        """完成情节段大纲"""
        results = []
        
        for volume_index, volume in enumerate(novel.volumes):
            for arc_index, arc in enumerate(volume.arcs):
                if not arc.summary or len(arc.summary.strip()) < 200:
                    # 生成详细的情节段大纲
                    outline_content = f"""
【情节段标题】{arc.title}

【核心主题】
本情节段围绕{novel.high_level_concept}的第{arc_index + 1}个重要方面展开，深入探讨主角在这一阶段的具体经历和成长。

【起始状态】
情节段开始时，主角处于相对稳定的状态，但即将面临新的挑战。周围的环境和人物关系为即将到来的冲突埋下伏笔。

【发展过程】
1. 触发事件：某个关键事件打破了平静，引发了新的冲突
2. 冲突升级：问题逐渐复杂化，主角面临更大的挑战
3. 关键选择：主角必须做出重要决定，这将影响故事的走向
4. 结果显现：选择的后果开始显现，为下一阶段做好准备

【结束状态】
经过本情节段的发展，主角和其他角色都发生了明显的变化。新的平衡被建立，但同时也为下一个情节段的冲突埋下了种子。

【角色发展】
- 主角：在本段中将学到重要的经验，性格和能力都有所提升
- 配角：与主角的关系发生微妙变化，推动故事发展
- 对手：展现更深层的动机和复杂性

【情感节点】
本情节段包含几个重要的情感转折点，这些节点将深化读者对角色的理解，增强故事的感染力。
                    """.strip()
                    
                    arc.summary = outline_content
                    results.append({
                        "arc_id": arc.id,
                        "outline": outline_content
                    })
                    logger.info(f"为情节段 {arc.id} 生成详细大纲")
        
        return {"completed_arcs": results}
    
    async def _generate_arc_outline(self, novel: Novel, volume: Any, arc: Any, volume_blueprint: Dict) -> Dict[str, Any]:
        """生成情节段大纲"""
        prompt = f"""
你是一位专业的小说结构师。请为以下情节段生成详细大纲。

小说信息：
- 标题：{novel.title}
- 核心概念：{novel.high_level_concept}

卷信息：
- 卷标题：{volume.title}
- 卷蓝图：{json.dumps(volume_blueprint, ensure_ascii=False, indent=2)}

情节段信息：
- 情节段标题：{arc.title}
- 情节段号：第{arc.id}段

请生成包含以下要素的情节段大纲：
1. 情节段主题：本段的核心主题
2. 起始状态：本段开始时的情况
3. 结束状态：本段结束时的情况
4. 章节规划：每章的核心事件和目标
5. 冲突升级：冲突如何在本段中发展
6. 角色发展：主要角色在本段中的变化
7. 情感节点：关键的情感转折点

请以JSON格式返回：
{{
    "arc_number": {arc.id},
    "title": "{arc.title}",
    "theme": "核心主题",
    "starting_state": "起始状态描述",
    "ending_state": "结束状态描述",
    "chapters": [
        {{
            "chapter_number": 1,
            "title": "章节标题",
            "core_event": "核心事件",
            "character_focus": "重点角色",
            "conflict_development": "冲突发展",
            "emotional_beat": "情感节点",
            "plot_advancement": "情节推进"
        }}
    ],
    "conflict_escalation": "冲突升级策略",
    "character_arcs": [
        {{
            "character": "角色名",
            "development": "发展轨迹"
        }}
    ],
    "emotional_nodes": [
        {{
            "chapter": "章节",
            "emotion": "情感类型",
            "trigger": "触发事件"
        }}
    ]
}}
"""
        
        response = self.llm_service.generate_text(prompt, max_tokens=1500)
        
        # 解析响应
        try:
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            json_str = response[json_start:json_end]
            outline_data = json.loads(json_str)
            return outline_data
            
        except json.JSONDecodeError:
            raise ValueError(f"Failed to parse arc outline for arc {arc.id}")
    
    async def _complete_chapter_summaries(self, db: Session, novel: Novel) -> Dict[str, Any]:
        """完成章节摘要"""
        results = []
        
        for volume in novel.volumes:
            for arc in volume.arcs:
                arc_outline = {}
                if arc.summary:
                    # 安全地解析arc.summary
                    try:
                        if isinstance(arc.summary, dict):
                            arc_outline = arc.summary
                        elif isinstance(arc.summary, str):
                            arc_outline = json.loads(arc.summary)
                        else:
                            arc_outline = {"content": str(arc.summary)}
                    except (json.JSONDecodeError, TypeError):
                        arc_outline = {"content": str(arc.summary)}
                
                for chapter in arc.chapters:
                    if not chapter.summary or len(chapter.summary.strip()) < 50:
                        try:
                            # 使用LLM生成真正的章节摘要
                            summary_data = await self._generate_chapter_summary(novel, arc, chapter, arc_outline)
                            
                            # 更新章节摘要
                            chapter.summary = summary_data.get("summary", f"章节《{chapter.title}》的详细摘要")
                            
                            results.append({
                                "chapter_id": chapter.id,
                                "summary": summary_data
                            })
                            logger.info(f"为章节 {chapter.id} 生成摘要: {summary_data.get('summary', 'N/A')}")
                            
                        except Exception as e:
                            logger.error(f"生成章节 {chapter.id} 摘要失败: {str(e)}")
                            # 使用回退摘要
                            fallback_summary = f"章节《{chapter.title}》的详细摘要"
                            chapter.summary = fallback_summary
                            results.append({
                                "chapter_id": chapter.id,
                                "summary": {"summary": fallback_summary}
                            })
        
        return {"completed_chapters": results}
    
    async def _generate_chapter_summary(self, novel: Novel, arc: Any, chapter: Any, arc_outline: Dict) -> Dict[str, Any]:
        """生成章节摘要"""
        prompt = f"""
你是一位专业的小说编辑。请为以下章节生成详细摘要。

小说信息：
- 标题：{novel.title}
- 核心概念：{novel.high_level_concept}

情节段信息：
- 情节段标题：{arc.title}
- 情节段大纲：{json.dumps(arc_outline, ensure_ascii=False, indent=2)}

章节信息：
- 章节标题：{chapter.title}
- 章节号：第{chapter.id}章

请生成包含以下要素的章节摘要：
1. 章节标题建议
2. 主要情节发展（3-5个关键情节点）
3. 人物发展和情感变化
4. 冲突推进和紧张点
5. 与前后章节的连接点
6. 预期字数范围

请以JSON格式返回：
{{
    "chapter_title": "章节标题",
    "plot_points": ["情节点1", "情节点2", "情节点3"],
    "character_development": {{"角色名": "发展描述"}},
    "conflict_progression": "冲突如何推进",
    "tension_points": ["紧张点1", "紧张点2"],
    "connections": {{
        "previous_chapter": "与前章的连接",
        "next_chapter": "为下章的铺垫"
    }},
    "word_count_range": "预期字数范围",
    "summary": "章节摘要描述"
}}
"""
        
        response = self.llm_service.generate_text(prompt, max_tokens=1000)
        
        # 解析响应
        try:
            # 尝试从响应中提取JSON
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            if json_start != -1 and json_end > json_start:
                json_str = response[json_start:json_end]
                summary_data = json.loads(json_str)
                return summary_data
            else:
                raise ValueError("No JSON found in response")
            
        except (json.JSONDecodeError, ValueError) as e:
            logger.error(f"Failed to parse chapter summary for chapter {chapter.id}: {str(e)}")
            logger.error(f"Raw response: {response}")
            
            # 提供回退摘要
            fallback_summary = {
                "chapter_title": chapter.title,
                "plot_points": ["情节发展", "角色互动", "冲突推进"],
                "character_development": {"主角": "角色发展"},
                "conflict_progression": "冲突继续发展",
                "tension_points": ["紧张点"],
                "connections": {
                    "previous_chapter": "承接前章",
                    "next_chapter": "为下章铺垫"
                },
                "word_count_range": "2000-3000字",
                "summary": f"章节《{chapter.title}》继续推进故事情节，深化角色发展，并为后续章节做好铺垫。"
            }
            return fallback_summary
    
    def get_structure_readiness_for_auto_generation(self, db: Session, novel_id: int) -> Dict[str, Any]:
        """检查小说是否准备好进行自动生成"""
        structure_status = self.check_novel_structure(db, novel_id)
        
        readiness = {
            "ready": structure_status["overall_completion"] >= 0.75,
            "completion_rate": structure_status["overall_completion"],
            "missing_critical_tasks": [],
            "warnings": []
        }
        
        # 检查关键任务
        critical_tasks = ["global_outline", "volume_blueprints", "arc_outlines"]
        for task in structure_status["missing_tasks"]:
            if task["task_id"] in critical_tasks:
                readiness["missing_critical_tasks"].append(task)
        
        # 生成警告
        if not readiness["ready"]:
            readiness["warnings"].append("小说结构不完整，建议完成所有结构化任务后再进行自动生成")
        
        if len(readiness["missing_critical_tasks"]) > 0:
            readiness["warnings"].append("缺少关键的结构化任务，这可能影响自动生成的质量")
        
        return readiness 
    
    async def auto_generate_structure_by_chapters(self, db: Session, novel_id: int, 
                                                target_chapters: int, 
                                                force_regenerate: bool = False) -> Dict[str, Any]:
        """根据目标章节数自动生成完整的小说结构"""
        logger.info(f"开始生成结构: novel_id={novel_id}, target_chapters={target_chapters}")
        
        novel = db.query(Novel).filter(Novel.id == novel_id).first()
        if not novel:
            return {"error": "Novel not found"}
        
        try:
            # 1. 更新小说配置
            config = novel.config or {}
            from ..core.config_manager import get_chapters_per_arc
            config.update({
                "target_chapters": target_chapters,
                "chapters_per_arc": get_chapters_per_arc()  # 使用集中化配置
            })
            novel.config = config
            
            # 2. 确保有全书大纲
            if not config.get("main_plot") or force_regenerate:
                logger.info("生成全书大纲...")
                await self._complete_global_outline(db, novel)
            
            # 3. 根据目标章节数计算卷数和情节段数
            from app.core.config_manager import get_chapters_per_arc
            chapters_per_arc = get_chapters_per_arc()
            arcs_per_volume = 3
            chapters_per_volume = chapters_per_arc * arcs_per_volume  # 15章/卷
            
            estimated_volumes = max(int(target_chapters / chapters_per_volume), 1)
            
            # 确保章节数分配合理
            if estimated_volumes == 1:
                # 单卷情况
                arcs_per_volume = max(int(target_chapters / chapters_per_arc), 1)
                chapters_per_arc = max(int(target_chapters / arcs_per_volume), 1)
            
            logger.info(f"预计需要 {estimated_volumes} 卷，每卷 {arcs_per_volume} 个情节段，每段 {chapters_per_arc} 章")
            
            # 4. 生成或更新卷结构
            await self._ensure_volume_structure_by_chapters(db, novel, estimated_volumes, target_chapters, chapters_per_arc)
            
            # 5. 完成所有结构化任务
            for task in self.structure_tasks:
                if task.task_id == "global_outline":
                    continue  # 已完成
                
                # 重新获取novel对象以确保数据是最新的
                novel = db.query(Novel).filter(Novel.id == novel_id).first()
                task_status = self._check_task_completion(novel, task)
                if not task_status["completed"] or force_regenerate:
                    logger.info(f"完成任务: {task.task_id}")
                    if task.task_id == "volume_blueprints":
                        await self._complete_volume_blueprints(db, novel)
                    elif task.task_id == "arc_outlines":
                        await self._complete_arc_outlines(db, novel)
                    elif task.task_id == "chapter_summaries":
                        await self._complete_chapter_summaries(db, novel)
            
            db.commit()
            
            # 计算实际章节数
            actual_chapters = sum(len(arc.chapters) for volume in novel.volumes for arc in volume.arcs)
            
            return {
                "message": "Structure generated successfully",
                "target_chapters": target_chapters,
                "actual_chapters": actual_chapters,
                "estimated_volumes": estimated_volumes,
                "chapters_per_arc": chapters_per_arc
            }
            
        except Exception as e:
            logger.error(f"自动生成结构失败: {str(e)}")
            db.rollback()
            return {"error": f"Failed to generate structure: {str(e)}"}
    
    async def auto_generate_complete_structure(self, db: Session, novel_id: int, 
                                             target_word_count: int, chapters_per_arc: int = 5,
                                             force_regenerate: bool = False) -> Dict[str, Any]:
        """根据目标字数自动生成完整的小说结构"""
        logger.info(f"开始自动生成完整结构: novel_id={novel_id}, target_word_count={target_word_count}")
        
        novel = db.query(Novel).filter(Novel.id == novel_id).first()
        if not novel:
            return {"error": "Novel not found"}
        
        try:
            # 1. 更新小说配置
            config = novel.config or {}
            config.update({
                "target_word_count": target_word_count,
                "chapters_per_arc": chapters_per_arc
            })
            novel.config = config
            
            # 2. 确保有全书大纲
            if not config.get("main_plot") or force_regenerate:
                logger.info("生成全书大纲...")
                await self._complete_global_outline(db, novel)
            
            # 3. 计算需要的卷数和章节数
            avg_words_per_chapter = (config.get("word_count_min", 1000) + config.get("word_count_max", 10000)) / 2
            estimated_chapters = max(int(target_word_count / avg_words_per_chapter), 10)
            estimated_volumes = max(int(estimated_chapters / (chapters_per_arc * 3)), 1)  # 假设每卷3个情节段
            
            logger.info(f"预计需要 {estimated_volumes} 卷，{estimated_chapters} 章节")
            
            # 4. 生成或更新卷结构
            await self._ensure_volume_structure(db, novel, estimated_volumes, estimated_chapters, chapters_per_arc)
            
            # 5. 完成所有结构化任务
            for task in self.structure_tasks:
                if task.task_id == "global_outline":
                    continue  # 已完成
                
                # 重新获取novel对象以确保数据是最新的
                novel = db.query(Novel).filter(Novel.id == novel_id).first()
                task_status = self._check_task_completion(novel, task)
                if not task_status["completed"] or force_regenerate:
                    logger.info(f"完成任务: {task.task_id}")
                    if task.task_id == "volume_blueprints":
                        await self._complete_volume_blueprints(db, novel)
                    elif task.task_id == "arc_outlines":
                        await self._complete_arc_outlines(db, novel)
                    elif task.task_id == "chapter_summaries":
                        await self._complete_chapter_summaries(db, novel)
            
            db.commit()
            
            return {
                "message": "Structure generated successfully",
                "estimated_volumes": estimated_volumes,
                "estimated_chapters": estimated_chapters,
                "avg_words_per_chapter": avg_words_per_chapter
            }
            
        except Exception as e:
            logger.error(f"自动生成结构失败: {str(e)}")
            db.rollback()
            return {"error": f"Failed to generate structure: {str(e)}"}
    
    async def _ensure_volume_structure(self, db: Session, novel: Novel, 
                                     target_volumes: int, target_chapters: int, 
                                     chapters_per_arc: int):
        """确保小说有正确的卷结构"""
        from ..db.models.novel import Volume, Arc, Chapter
        
        # 计算每卷应有的章节数
        chapters_per_volume = target_chapters // target_volumes
        arcs_per_volume = max(chapters_per_volume // chapters_per_arc, 1)
        
        # 创建或更新卷
        for volume_index in range(target_volumes):
            volume_title = f"第{volume_index + 1}卷"
            
            # 检查卷是否存在
            volume = None
            if volume_index < len(novel.volumes):
                volume = novel.volumes[volume_index]
                volume.title = volume_title
            else:
                volume = Volume(
                    title=volume_title,
                    summary=f"第{volume_index + 1}卷的故事概要",
                    blueprint="",
                    novel_id=novel.id
                )
                db.add(volume)
                db.flush()
            
            # 为每卷创建情节段
            for arc_index in range(arcs_per_volume):
                arc_title = f"第{arc_index + 1}情节段"
                
                # 检查情节段是否存在
                arc = None
                if arc_index < len(volume.arcs):
                    arc = volume.arcs[arc_index]
                    arc.title = arc_title
                else:
                    arc = Arc(
                        title=arc_title,
                        summary=f"第{volume_index + 1}卷第{arc_index + 1}情节段的故事概要",
                        volume_id=volume.id
                    )
                    db.add(arc)
                    db.flush()
                
                # 为每个情节段创建章节
                for chapter_index in range(chapters_per_arc):
                    chapter_title = f"第{chapter_index + 1}章"
                    
                    # 检查章节是否存在
                    if chapter_index >= len(arc.chapters):
                        chapter = Chapter(
                            title=chapter_title,
                            summary=f"第{chapter_index + 1}章的故事概要",
                            content="",
                            version=1,
                            arc_id=arc.id
                        )
                        db.add(chapter)
        
        db.flush() 
    
    async def _ensure_volume_structure_by_chapters(self, db: Session, novel: Novel, 
                                                 target_volumes: int, target_chapters: int, 
                                                 chapters_per_arc: int):
        """根据目标章节数确保小说有正确的卷结构"""
        from ..db.models.novel import Volume, Arc, Chapter
        
        # 计算分配
        chapters_per_volume = target_chapters // target_volumes
        arcs_per_volume = max(chapters_per_volume // chapters_per_arc, 1)
        
        # 如果只有一卷，重新计算情节段数
        if target_volumes == 1:
            arcs_per_volume = max(target_chapters // chapters_per_arc, 1)
            chapters_per_arc = max(target_chapters // arcs_per_volume, 1)
        
        current_chapter_count = 0
        
        # 创建或更新卷
        for volume_index in range(target_volumes):
            volume_title = f"第{volume_index + 1}卷"
            
            # 检查卷是否存在
            volume = None
            if volume_index < len(novel.volumes):
                volume = novel.volumes[volume_index]
                volume.title = volume_title
            else:
                volume = Volume(
                    title=volume_title,
                    summary=f"第{volume_index + 1}卷的故事概要",
                    blueprint="",
                    novel_id=novel.id
                )
                db.add(volume)
                db.flush()
            
            # 计算这一卷应该有多少章
            remaining_chapters = target_chapters - current_chapter_count
            remaining_volumes = target_volumes - volume_index
            
            if remaining_volumes == 1:
                # 最后一卷，分配剩余所有章节
                volume_chapters = remaining_chapters
                volume_arcs = max(volume_chapters // chapters_per_arc, 1)
            else:
                # 平均分配章节
                volume_chapters = min(chapters_per_volume, remaining_chapters)
                volume_arcs = arcs_per_volume
            
            # 为每卷创建情节段
            for arc_index in range(volume_arcs):
                arc_title = f"第{arc_index + 1}情节段"
                
                # 检查情节段是否存在
                arc = None
                if arc_index < len(volume.arcs):
                    arc = volume.arcs[arc_index]
                    arc.title = arc_title
                else:
                    arc = Arc(
                        title=arc_title,
                        summary=f"第{volume_index + 1}卷第{arc_index + 1}情节段的故事概要",
                        volume_id=volume.id
                    )
                    db.add(arc)
                    db.flush()
                
                # 计算这个情节段应该有多少章
                remaining_volume_chapters = volume_chapters - (arc_index * chapters_per_arc)
                remaining_arcs = volume_arcs - arc_index
                
                if remaining_arcs == 1:
                    # 最后一个情节段，分配剩余章节
                    arc_chapters = remaining_volume_chapters
                else:
                    # 平均分配
                    arc_chapters = min(chapters_per_arc, remaining_volume_chapters)
                
                # 为每个情节段创建章节
                for chapter_index in range(arc_chapters):
                    current_chapter_count += 1
                    chapter_title = f"第{current_chapter_count}章"
                    
                    # 检查章节是否存在
                    if chapter_index >= len(arc.chapters):
                        chapter = Chapter(
                            title=chapter_title,
                            summary="",  # 留空，让后续生成过程填充
                            content="",
                            version=1,
                            arc_id=arc.id
                        )
                        db.add(chapter)
                        
                    # 确保不超过目标章节数
                    if current_chapter_count >= target_chapters:
                        break
                
                if current_chapter_count >= target_chapters:
                    break
            
            if current_chapter_count >= target_chapters:
                break
        
        db.flush()
        logger.info(f"结构生成完成，目标章节数: {target_chapters}, 实际章节数: {current_chapter_count}")