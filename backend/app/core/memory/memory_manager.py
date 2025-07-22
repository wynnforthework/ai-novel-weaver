import json
from typing import Dict, List, Any, Optional
from ...models.novel import Novel, Volume, Arc, Chapter

class MemoryManager:
    """
    中央记忆管理系统，负责存储、更新和检索小说创作过程中的各类信息。
    作为智能体之间的信息桥梁，确保上下文的连贯性和一致性。
    """
    
    def __init__(self, novel_id: int):
        """初始化记忆管理器"""
        self.novel_id = novel_id
        self.world_state = {}  # 世界状态信息
        self.characters = {}   # 角色信息
        self.story_progress = {}  # 故事进度信息
        self.recent_chapters = []  # 最近章节的摘要
        self.blueprint = {}    # 故事蓝图
        self.current_arc_outline = ""  # 当前情节弧线大纲
        self.quality_metrics = {}  # 质量评估指标
    
    def update_world_state(self, new_state: Dict) -> None:
        """更新世界状态信息"""
        # 合并新的世界状态信息，保留历史信息
        for category, items in new_state.items():
            if category not in self.world_state:
                self.world_state[category] = []
            
            # 对于列表类型的数据，添加新项目
            if isinstance(items, list):
                for item in items:
                    if item not in self.world_state[category]:
                        self.world_state[category].append(item)
            # 对于字典类型的数据，更新或添加条目
            elif isinstance(items, dict):
                if not isinstance(self.world_state[category], dict):
                    self.world_state[category] = {}
                for key, value in items.items():
                    self.world_state[category][key] = value
    
    def update_character_info(self, character_updates: Dict) -> None:
        """更新角色信息"""
        for character_name, updates in character_updates.items():
            if character_name not in self.characters:
                self.characters[character_name] = {}
            
            for update_type, update_data in updates.items():
                if update_type not in self.characters[character_name]:
                    self.characters[character_name][update_type] = []
                
                # 添加新的角色信息
                if isinstance(update_data, list):
                    for item in update_data:
                        if item not in self.characters[character_name][update_type]:
                            self.characters[character_name][update_type].append(item)
                else:
                    self.characters[character_name][update_type] = update_data
    
    def add_chapter_summary(self, chapter_id: int, title: str, summary: str) -> None:
        """添加章节摘要到最近章节列表"""
        # 保持最近10个章节的摘要
        self.recent_chapters.append({
            "id": chapter_id,
            "title": title,
            "summary": summary
        })
        if len(self.recent_chapters) > 10:
            self.recent_chapters.pop(0)
    
    def set_story_blueprint(self, blueprint) -> None:
        """设置或更新故事蓝图"""
        if isinstance(blueprint, str):
            # 如果是字符串，尝试解析为JSON
            try:
                parsed_blueprint = json.loads(blueprint)
                self.blueprint = parsed_blueprint
            except json.JSONDecodeError:
                # 如果解析失败，保存为原始文本
                self.blueprint = {"raw_blueprint": blueprint}
        elif isinstance(blueprint, dict):
            self.blueprint = blueprint
        else:
            # 其他类型，转换为字符串保存
            self.blueprint = {"raw_blueprint": str(blueprint)}
    
    def set_arc_outline(self, arc_outline: str) -> None:
        """设置当前情节弧线大纲"""
        self.current_arc_outline = arc_outline
    
    def update_quality_metrics(self, metrics: Dict) -> None:
        """更新质量评估指标"""
        self.quality_metrics.update(metrics)
    
    def get_context_for_chapter_creation(self) -> Dict:
        """获取用于章节创作的上下文信息"""
        return {
            "recent_chapters": self.recent_chapters,
            "world_state": self.world_state,
            "characters": self.characters,
            "current_arc_outline": self.current_arc_outline
        }
    
    def get_context_for_arc_planning(self, volume_id: int) -> Dict:
        """获取用于情节弧线规划的上下文信息"""
        # 从蓝图中提取相关卷的信息
        volume_blueprint = self._extract_volume_blueprint(volume_id)
        
        return {
            "volume_blueprint": volume_blueprint,
            "world_state": self.world_state,
            "characters": self.characters,
            "story_progress": self.story_progress
        }
    
    def get_full_context(self) -> Dict:
        """获取完整的上下文信息"""
        return {
            "world_state": self.world_state,
            "characters": self.characters,
            "story_progress": self.story_progress,
            "recent_chapters": self.recent_chapters,
            "blueprint": self.blueprint,
            "current_arc_outline": self.current_arc_outline,
            "quality_metrics": self.quality_metrics
        }
    
    def _extract_volume_blueprint(self, volume_id: int) -> str:
        """从蓝图中提取特定卷的信息"""
        try:
            # 尝试解析结构化蓝图
            if isinstance(self.blueprint, dict):
                story_blueprint = self.blueprint.get('story_blueprint')
                if story_blueprint and isinstance(story_blueprint, dict):
                    volumes = story_blueprint.get('volumes', [])

                    # 查找对应的卷（volume_id通常从1开始）
                    target_volume = None
                    for volume in volumes:
                        if volume.get('volume_number') == volume_id:
                            target_volume = volume
                            break

                    if target_volume:
                        # 返回特定卷的详细信息
                        volume_info = {
                            "volume_blueprint": target_volume,
                            "overall_theme": story_blueprint.get('overall_theme'),
                            "main_storyline": story_blueprint.get('main_storyline'),
                            "character_arcs": story_blueprint.get('character_arcs', {}),
                            "world_progression": story_blueprint.get('world_progression', {}),
                            "hooks_and_mysteries": story_blueprint.get('hooks_and_mysteries', [])
                        }
                        return json.dumps(volume_info, ensure_ascii=False)

                # 如果是旧格式的蓝图，尝试解析
                if 'full_blueprint' in self.blueprint:
                    full_blueprint = self.blueprint['full_blueprint']
                    if isinstance(full_blueprint, str):
                        # 尝试从文本中提取卷信息
                        return self._extract_volume_from_text(full_blueprint, volume_id)

            # 如果无法解析结构化数据，返回整个蓝图
            return json.dumps(self.blueprint, ensure_ascii=False)

        except Exception as e:
            print(f"提取卷蓝图时出错: {e}")
            # 出错时返回整个蓝图
            return json.dumps(self.blueprint, ensure_ascii=False)

    def _extract_volume_from_text(self, blueprint_text: str, volume_id: int) -> str:
        """从文本蓝图中提取卷信息"""
        try:
            # 简单的文本解析，查找卷相关信息
            lines = blueprint_text.split('\n')
            volume_info = []
            in_volume_section = False

            for line in lines:
                # 查找卷标题或卷相关信息
                if f"第{volume_id}卷" in line or f"卷{volume_id}" in line or f"Volume {volume_id}" in line:
                    in_volume_section = True
                    volume_info.append(line)
                elif in_volume_section:
                    # 如果遇到下一卷，停止收集
                    if any(f"第{i}卷" in line or f"卷{i}" in line or f"Volume {i}" in line
                           for i in range(volume_id + 1, volume_id + 5)):
                        break
                    volume_info.append(line)

            if volume_info:
                return '\n'.join(volume_info)
            else:
                return blueprint_text  # 如果找不到特定卷信息，返回全部

        except Exception as e:
            print(f"从文本提取卷信息时出错: {e}")
            return blueprint_text
    
    def save_to_db(self, db) -> None:
        """将记忆状态保存到数据库
        
        Args:
            db: 数据库会话
        """
        from ...db.models.memory import NovelMemory, RecentChapterMemory, WorldStateEntry, CharacterEntry
        
        # 查找或创建NovelMemory记录
        memory = db.query(NovelMemory).filter(NovelMemory.novel_id == self.novel_id).first()
        if not memory:
            memory = NovelMemory(
                novel_id=self.novel_id,
                world_state={},
                characters={},
                story_progress={},
                blueprint={},
                quality_metrics={}
            )
            db.add(memory)
            db.flush()  # 获取ID
        
        # 更新记忆状态
        memory.world_state = self.world_state
        memory.characters = self.characters
        memory.story_progress = self.story_progress
        memory.blueprint = self.blueprint
        memory.quality_metrics = self.quality_metrics
        
        # 清除旧的最近章节记录
        db.query(RecentChapterMemory).filter(RecentChapterMemory.novel_memory_id == memory.id).delete()
        
        # 添加新的最近章节记录
        for i, chapter in enumerate(self.recent_chapters):
            recent_chapter = RecentChapterMemory(
                novel_memory_id=memory.id,
                chapter_id=chapter.get("id", -1),
                title=chapter.get("title", ""),
                summary=chapter.get("summary", ""),
                order=i
            )
            db.add(recent_chapter)
        
        # 保存世界状态条目
        for category, items in self.world_state.items():
            if isinstance(items, list):
                for item in items:
                    if isinstance(item, dict) and "name" in item and "description" in item:
                        # 检查是否已存在相同条目
                        existing = db.query(WorldStateEntry).filter(
                            WorldStateEntry.novel_id == self.novel_id,
                            WorldStateEntry.category == category,
                            WorldStateEntry.name == item["name"]
                        ).first()
                        
                        if existing:
                            # 更新现有条目
                            existing.description = item["description"]
                        else:
                            # 创建新条目
                            entry = WorldStateEntry(
                                novel_id=self.novel_id,
                                category=category,
                                name=item["name"],
                                description=item["description"]
                            )
                            db.add(entry)
                    elif isinstance(item, str):
                        # 对于没有名称的条目，如lore
                        existing = db.query(WorldStateEntry).filter(
                            WorldStateEntry.novel_id == self.novel_id,
                            WorldStateEntry.category == category,
                            WorldStateEntry.description == item
                        ).first()
                        
                        if not existing:
                            entry = WorldStateEntry(
                                novel_id=self.novel_id,
                                category=category,
                                description=item
                            )
                            db.add(entry)
        
        # 保存角色条目
        for character_name, character_data in self.characters.items():
            for entry_type, entries in character_data.items():
                if isinstance(entries, list):
                    for entry_value in entries:
                        # 检查是否已存在相同条目
                        existing = db.query(CharacterEntry).filter(
                            CharacterEntry.novel_id == self.novel_id,
                            CharacterEntry.character_name == character_name,
                            CharacterEntry.entry_type == entry_type,
                            CharacterEntry.entry_value == entry_value
                        ).first()
                        
                        if not existing:
                            entry = CharacterEntry(
                                novel_id=self.novel_id,
                                character_name=character_name,
                                entry_type=entry_type,
                                entry_value=entry_value
                            )
                            db.add(entry)
        
        db.commit()
    
    @classmethod
    def load_from_db(cls, novel_id: int, db) -> 'MemoryManager':
        """从数据库加载记忆状态
        
        Args:
            novel_id: 小说ID
            db: 数据库会话
            
        Returns:
            记忆管理器实例
        """
        from ...db.models.memory import NovelMemory, RecentChapterMemory
        
        # 创建新的记忆管理器实例
        memory_manager = cls(novel_id)
        
        # 查找NovelMemory记录
        memory = db.query(NovelMemory).filter(NovelMemory.novel_id == novel_id).first()
        if not memory:
            return memory_manager  # 如果没有找到记录，返回空的记忆管理器
        
        # 加载记忆状态
        memory_manager.world_state = memory.world_state
        memory_manager.characters = memory.characters
        memory_manager.story_progress = memory.story_progress
        memory_manager.blueprint = memory.blueprint
        memory_manager.quality_metrics = memory.quality_metrics
        
        # 加载最近章节记录
        recent_chapters = db.query(RecentChapterMemory).filter(
            RecentChapterMemory.novel_memory_id == memory.id
        ).order_by(RecentChapterMemory.order).all()
        
        memory_manager.recent_chapters = [
            {
                "id": chapter.chapter_id,
                "title": chapter.title,
                "summary": chapter.summary
            }
            for chapter in recent_chapters
        ]
        
        return memory_manager