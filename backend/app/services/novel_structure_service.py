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
        
        # 临时测试实现：不调用LLM，直接返回模拟数据
        logger.info(f"为小说 '{novel.title}' 生成全书大纲，概念: {concept}")
        
        # 模拟的大纲数据
        outline_data = {
            "main_plot": f"基于'{concept}'的主要情节线发展",
            "key_characters": [
                {
                    "name": "主角",
                    "role": "故事主人公",
                    "characteristics": "勇敢、智慧、有正义感"
                },
                {
                    "name": "导师",
                    "role": "指导者",
                    "characteristics": "博学、慈祥、有经验"
                }
            ],
            "world_setting": f"围绕'{concept}'构建的世界背景设定",
            "themes": ["成长", "友情", "正义"]
        }
        
        # 更新小说配置
        config.update(outline_data)
        novel.config = config
        
        logger.info(f"全书大纲生成完成: {outline_data}")
        return outline_data
    
    async def _complete_volume_blueprints(self, db: Session, novel: Novel) -> Dict[str, Any]:
        """完成分卷蓝图"""
        results = []
        
        for volume in novel.volumes:
            if not volume.blueprint or len(volume.blueprint.strip()) < 100:
                # 生成简单的卷级蓝图
                blueprint_data = {
                    "core_conflict": f"卷《{volume.title}》的核心冲突",
                    "key_characters": ["主角", "配角"],
                    "emotional_arc": "情感发展弧线",
                    "climax_events": ["关键事件1", "关键事件2"]
                }
                volume.blueprint = json.dumps(blueprint_data, ensure_ascii=False)
                results.append({
                    "volume_id": volume.id,
                    "blueprint": blueprint_data
                })
                logger.info(f"为卷 {volume.id} 生成蓝图: {blueprint_data}")
        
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
        
        for volume in novel.volumes:
            for arc in volume.arcs:
                if not arc.summary or len(arc.summary.strip()) < 200:
                    # 生成简单的情节段大纲
                    outline_data = {
                        "theme": f"情节段《{arc.title}》的主题",
                        "starting_state": "起始状态描述",
                        "ending_state": "结束状态描述",
                        "chapters": ["章节1", "章节2", "章节3"]
                    }
                    arc.summary = json.dumps(outline_data, ensure_ascii=False)
                    results.append({
                        "arc_id": arc.id,
                        "outline": outline_data
                    })
                    logger.info(f"为情节段 {arc.id} 生成大纲: {outline_data}")
        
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
                    try:
                        arc_outline = json.loads(arc.summary)
                    except json.JSONDecodeError:
                        pass
                
                for chapter in arc.chapters:
                    if not chapter.summary or len(chapter.summary.strip()) < 50:
                        # 生成简单的章节摘要
                        summary_data = {
                            "summary": f"章节《{chapter.title}》的详细摘要",
                            "plot_points": ["情节点1", "情节点2"],
                            "character_development": "角色发展描述"
                        }
                        chapter.summary = summary_data["summary"]
                        results.append({
                            "chapter_id": chapter.id,
                            "summary": summary_data
                        })
                        logger.info(f"为章节 {chapter.id} 生成摘要: {summary_data}")
        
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
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            json_str = response[json_start:json_end]
            summary_data = json.loads(json_str)
            return summary_data
            
        except json.JSONDecodeError:
            raise ValueError(f"Failed to parse chapter summary for chapter {chapter.id}")
    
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