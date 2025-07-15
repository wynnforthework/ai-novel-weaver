from typing import Dict, Any, List, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import json
import logging
# from sqlalchemy.orm import Session
# from ..database import get_db
# from ..models import Novel, Chapter

logger = logging.getLogger(__name__)

class MemoryLayerType(Enum):
    """记忆层类型"""
    WORLD_STATE = "world_state"
    CHARACTER = "character"
    PLOT = "plot"
    TIMELINE = "timeline"
    VOICE = "voice"

@dataclass
class MemoryEntry:
    """记忆条目"""
    id: str
    layer_type: MemoryLayerType
    content: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
    chapter_id: Optional[int] = None
    importance: float = 0.5  # 重要性评分 0-1
    tags: Set[str] = field(default_factory=set)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "layer_type": self.layer_type.value,
            "content": self.content,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "chapter_id": self.chapter_id,
            "importance": self.importance,
            "tags": list(self.tags)
        }

class MemoryLayer:
    """记忆层基类"""
    
    def __init__(self, layer_type: MemoryLayerType):
        self.layer_type = layer_type
        self.entries: Dict[str, MemoryEntry] = {}
        self.logger = logging.getLogger(f"memory.{layer_type.value}")
    
    def add_entry(self, entry: MemoryEntry):
        """添加记忆条目"""
        self.entries[entry.id] = entry
        self.logger.debug(f"添加记忆条目: {entry.id}")
    
    def get_entry(self, entry_id: str) -> Optional[MemoryEntry]:
        """获取记忆条目"""
        return self.entries.get(entry_id)
    
    def update_entry(self, entry_id: str, content: Dict[str, Any]):
        """更新记忆条目"""
        if entry_id in self.entries:
            self.entries[entry_id].content.update(content)
            self.entries[entry_id].updated_at = datetime.now()
            self.logger.debug(f"更新记忆条目: {entry_id}")
    
    def search_entries(self, query: str, tags: Optional[Set[str]] = None) -> List[MemoryEntry]:
        """搜索记忆条目"""
        results = []
        for entry in self.entries.values():
            # 简单的文本搜索
            if query.lower() in json.dumps(entry.content).lower():
                if tags is None or tags.intersection(entry.tags):
                    results.append(entry)
        
        # 按重要性排序
        return sorted(results, key=lambda x: x.importance, reverse=True)
    
    def get_recent_entries(self, limit: int = 10) -> List[MemoryEntry]:
        """获取最近的记忆条目"""
        return sorted(
            self.entries.values(),
            key=lambda x: x.updated_at,
            reverse=True
        )[:limit]

class WorldStateLayer(MemoryLayer):
    """世界状态层"""
    
    def __init__(self):
        super().__init__(MemoryLayerType.WORLD_STATE)
    
    def update_world_fact(self, fact_id: str, fact_content: Dict[str, Any], chapter_id: int):
        """更新世界事实"""
        entry = MemoryEntry(
            id=fact_id,
            layer_type=self.layer_type,
            content=fact_content,
            created_at=datetime.now(),
            updated_at=datetime.now(),
            chapter_id=chapter_id,
            importance=0.8,
            tags={"world_fact"}
        )
        self.add_entry(entry)

class CharacterLayer(MemoryLayer):
    """角色层"""
    
    def __init__(self):
        super().__init__(MemoryLayerType.CHARACTER)
    
    def update_character_state(self, character_name: str, state_update: Dict[str, Any], chapter_id: int):
        """更新角色状态"""
        entry_id = f"character_{character_name}"
        
        if entry_id in self.entries:
            self.update_entry(entry_id, state_update)
        else:
            entry = MemoryEntry(
                id=entry_id,
                layer_type=self.layer_type,
                content={"name": character_name, **state_update},
                created_at=datetime.now(),
                updated_at=datetime.now(),
                chapter_id=chapter_id,
                importance=0.9,
                tags={"character", character_name}
            )
            self.add_entry(entry)

class PlotLayer(MemoryLayer):
    """情节层"""
    
    def __init__(self):
        super().__init__(MemoryLayerType.PLOT)
        self.foreshadows: Dict[str, Dict[str, Any]] = {}  # 伏笔跟踪
    
    def add_foreshadow(self, foreshadow_id: str, content: Dict[str, Any], chapter_id: int):
        """添加伏笔"""
        entry = MemoryEntry(
            id=foreshadow_id,
            layer_type=self.layer_type,
            content=content,
            created_at=datetime.now(),
            updated_at=datetime.now(),
            chapter_id=chapter_id,
            importance=0.7,
            tags={"foreshadow", "unresolved"}
        )
        self.add_entry(entry)
        self.foreshadows[foreshadow_id] = content
    
    def resolve_foreshadow(self, foreshadow_id: str, resolution: Dict[str, Any], chapter_id: int):
        """解决伏笔"""
        if foreshadow_id in self.entries:
            entry = self.entries[foreshadow_id]
            entry.content.update({"resolution": resolution, "resolved_at": chapter_id})
            entry.tags.discard("unresolved")
            entry.tags.add("resolved")
            entry.updated_at = datetime.now()
    
    def get_unresolved_foreshadows(self) -> List[MemoryEntry]:
        """获取未解决的伏笔"""
        return [entry for entry in self.entries.values() if "unresolved" in entry.tags]

class TimelineLayer(MemoryLayer):
    """时间轴层"""
    
    def __init__(self):
        super().__init__(MemoryLayerType.TIMELINE)
        self.events: List[Dict[str, Any]] = []
    
    def add_event(self, event_id: str, event_data: Dict[str, Any], chapter_id: int):
        """添加时间轴事件"""
        entry = MemoryEntry(
            id=event_id,
            layer_type=self.layer_type,
            content=event_data,
            created_at=datetime.now(),
            updated_at=datetime.now(),
            chapter_id=chapter_id,
            importance=0.6,
            tags={"timeline_event"}
        )
        self.add_entry(entry)
        self.events.append(event_data)
        self.events.sort(key=lambda x: x.get("timestamp", 0))  # 按时间排序
    
    def validate_timeline_consistency(self) -> List[str]:
        """验证时间轴一致性"""
        inconsistencies = []
        # 简单的时间轴一致性检查
        for i in range(1, len(self.events)):
            if self.events[i].get("timestamp", 0) < self.events[i-1].get("timestamp", 0):
                inconsistencies.append(f"时间轴不一致: {self.events[i]['description']}")
        return inconsistencies

class VoiceLayer(MemoryLayer):
    """声音层"""
    
    def __init__(self):
        super().__init__(MemoryLayerType.VOICE)
        self.character_voices: Dict[str, Dict[str, Any]] = {}
    
    def update_character_voice(self, character_name: str, voice_data: Dict[str, Any], chapter_id: int):
        """更新角色声音特征"""
        entry_id = f"voice_{character_name}"
        
        if entry_id in self.entries:
            self.update_entry(entry_id, voice_data)
        else:
            entry = MemoryEntry(
                id=entry_id,
                layer_type=self.layer_type,
                content={"character": character_name, **voice_data},
                created_at=datetime.now(),
                updated_at=datetime.now(),
                chapter_id=chapter_id,
                importance=0.8,
                tags={"voice", character_name}
            )
            self.add_entry(entry)
        
        self.character_voices[character_name] = voice_data

class MemoryFabric:
    """记忆网络 - 整合所有记忆层"""
    
    def __init__(self, novel_id: int):
        self.novel_id = novel_id
        self.world_state = WorldStateLayer()
        self.character = CharacterLayer()
        self.plot = PlotLayer()
        self.timeline = TimelineLayer()
        self.voice = VoiceLayer()
        
        self.layers = {
            MemoryLayerType.WORLD_STATE: self.world_state,
            MemoryLayerType.CHARACTER: self.character,
            MemoryLayerType.PLOT: self.plot,
            MemoryLayerType.TIMELINE: self.timeline,
            MemoryLayerType.VOICE: self.voice
        }
        
        self.logger = logging.getLogger(f"memory_fabric.{novel_id}")
    
    def get_layer(self, layer_type: MemoryLayerType) -> MemoryLayer:
        """获取指定类型的记忆层"""
        return self.layers[layer_type]
    
    def search_across_layers(self, query: str, layer_types: Optional[List[MemoryLayerType]] = None) -> Dict[str, List[MemoryEntry]]:
        """跨层搜索"""
        if layer_types is None:
            layer_types = list(MemoryLayerType)
        
        results = {}
        for layer_type in layer_types:
            layer = self.layers[layer_type]
            results[layer_type.value] = layer.search_entries(query)
        
        return results
    
    def get_context_for_chapter(self, chapter_id: int, context_window: int = 5) -> Dict[str, Any]:
        """获取章节相关的上下文"""
        context = {}
        
        # 获取相关章节范围内的记忆
        for layer_type, layer in self.layers.items():
            layer_context = []
            for entry in layer.entries.values():
                if entry.chapter_id and abs(entry.chapter_id - chapter_id) <= context_window:
                    layer_context.append(entry.to_dict())
            
            # 按重要性排序
            layer_context.sort(key=lambda x: x["importance"], reverse=True)
            context[layer_type.value] = layer_context[:10]  # 限制数量
        
        return context
    
    def update_from_chapter(self, chapter_content: str, chapter_id: int):
        """从章节内容更新记忆"""
        # 这里应该使用LLM来分析章节内容并提取信息
        # 暂时使用简单的实现
        self.logger.info(f"从章节 {chapter_id} 更新记忆")
        
        # 示例：简单的关键词提取和记忆更新
        # 实际实现中应该使用更复杂的NLP技术
        pass
    
    def get_memory_summary(self) -> Dict[str, Any]:
        """获取记忆摘要"""
        summary = {
            "novel_id": self.novel_id,
            "layers": {}
        }
        
        for layer_type, layer in self.layers.items():
            summary["layers"][layer_type.value] = {
                "entry_count": len(layer.entries),
                "recent_entries": len(layer.get_recent_entries(5))
            }
        
        return summary
    
    def export_memory(self) -> Dict[str, Any]:
        """导出记忆数据"""
        export_data = {
            "novel_id": self.novel_id,
            "exported_at": datetime.now().isoformat(),
            "layers": {}
        }
        
        for layer_type, layer in self.layers.items():
            export_data["layers"][layer_type.value] = {
                entry_id: entry.to_dict() 
                for entry_id, entry in layer.entries.items()
            }
        
        return export_data
    
    def import_memory(self, import_data: Dict[str, Any]):
        """导入记忆数据"""
        if import_data.get("novel_id") != self.novel_id:
            raise ValueError("记忆数据的novel_id不匹配")
        
        for layer_type_str, layer_data in import_data.get("layers", {}).items():
            layer_type = MemoryLayerType(layer_type_str)
            layer = self.layers[layer_type]
            
            for entry_id, entry_data in layer_data.items():
                entry = MemoryEntry(
                    id=entry_data["id"],
                    layer_type=layer_type,
                    content=entry_data["content"],
                    created_at=datetime.fromisoformat(entry_data["created_at"]),
                    updated_at=datetime.fromisoformat(entry_data["updated_at"]),
                    chapter_id=entry_data.get("chapter_id"),
                    importance=entry_data.get("importance", 0.5),
                    tags=set(entry_data.get("tags", []))
                )
                layer.add_entry(entry)
        
        self.logger.info("记忆数据导入完成") 