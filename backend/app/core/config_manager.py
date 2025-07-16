"""
集中化配置管理器
统一管理小说相关的默认配置，避免配置分散在多个文件中
"""

from typing import Dict, Any
from dataclasses import dataclass
import os
import json
from pathlib import Path


@dataclass
class NovelDefaultConfig:
    """小说默认配置"""
    # 基本配置
    language: str = "Chinese"
    target_word_count: int = 1000000
    chapters_per_arc: int = 10
    
    # 章节字数配置 - 只保留最小值
    chapter_word_count_min: int = 1000
    
    # 自动写作配置
    auto_novel_chapter_word_count: int = 1000
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "language": self.language,
            "target_word_count": self.target_word_count,
            "chapters_per_arc": self.chapters_per_arc,
            "word_count_min": self.chapter_word_count_min,  # 保持与现有API兼容
            "chapter_word_count": self.auto_novel_chapter_word_count
        }


class ConfigManager:
    """配置管理器"""
    
    def __init__(self):
        self._config = NovelDefaultConfig()
        self._config_file = Path(__file__).parent.parent.parent / "novel_config.json"
        self._load_config()
    
    def _load_config(self):
        """从配置文件加载配置"""
        if self._config_file.exists():
            try:
                with open(self._config_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # 更新配置
                    if "chapter_word_count_min" in data:
                        self._config.chapter_word_count_min = data["chapter_word_count_min"]
                    if "language" in data:
                        self._config.language = data["language"]
                    if "target_word_count" in data:
                        self._config.target_word_count = data["target_word_count"]
                    if "chapters_per_arc" in data:
                        self._config.chapters_per_arc = data["chapters_per_arc"]
                    if "auto_novel_chapter_word_count" in data:
                        self._config.auto_novel_chapter_word_count = data["auto_novel_chapter_word_count"]
            except Exception as e:
                print(f"加载配置文件失败: {e}")
    
    def save_config(self):
        """保存配置到文件"""
        try:
            with open(self._config_file, 'w', encoding='utf-8') as f:
                json.dump({
                    "chapter_word_count_min": self._config.chapter_word_count_min,
                    "language": self._config.language,
                    "target_word_count": self._config.target_word_count,
                    "chapters_per_arc": self._config.chapters_per_arc,
                    "auto_novel_chapter_word_count": self._config.auto_novel_chapter_word_count
                }, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"保存配置文件失败: {e}")
    
    def get_default_novel_config(self) -> Dict[str, Any]:
        """获取默认小说配置"""
        return self._config.to_dict()
    
    def get_chapter_word_count_min(self) -> int:
        """获取章节最小字数"""
        return self._config.chapter_word_count_min
    
    def get_auto_novel_chapter_word_count(self) -> int:
        """获取自动写作章节字数"""
        return self._config.auto_novel_chapter_word_count
    
    def get_target_word_count(self) -> int:
        """获取目标字数"""
        return self._config.target_word_count
    
    def get_chapters_per_arc(self) -> int:
        """获取每段章节数"""
        return self._config.chapters_per_arc
    
    def get_language(self) -> str:
        """获取语言"""
        return self._config.language
    
    def update_chapter_word_count_min(self, value: int):
        """更新章节最小字数"""
        self._config.chapter_word_count_min = value
        self.save_config()
    
    def update_auto_novel_chapter_word_count(self, value: int):
        """更新自动写作章节字数"""
        self._config.auto_novel_chapter_word_count = value
        self.save_config()
    
    def update_target_word_count(self, value: int):
        """更新目标字数"""
        self._config.target_word_count = value
        self.save_config()
    
    def update_chapters_per_arc(self, value: int):
        """更新每段章节数"""
        self._config.chapters_per_arc = value
        self.save_config()
    
    def update_language(self, value: str):
        """更新语言"""
        self._config.language = value
        self.save_config()


# 全局配置管理器实例
_config_manager = ConfigManager()

def get_config_manager() -> ConfigManager:
    """获取配置管理器实例"""
    return _config_manager 