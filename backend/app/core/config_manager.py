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
    
    # 章节字数配置
    word_count_min: int = 1000
    word_count_max: int = 3000
    
    # 自动写作配置
    auto_novel_chapter_word_count: int = 1000
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "language": self.language,
            "target_word_count": self.target_word_count,
            "chapters_per_arc": self.chapters_per_arc,
            "word_count_min": self.word_count_min,
            "word_count_max": self.word_count_max,
            "auto_novel_chapter_word_count": self.auto_novel_chapter_word_count
        }


class ConfigManager:
    """配置管理器单例"""
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._config = NovelDefaultConfig()
        return cls._instance
    
    def get_default_novel_config(self) -> Dict[str, Any]:
        """获取默认小说配置"""
        return self._config.to_dict()
    
    def get_language(self) -> str:
        """获取默认语言"""
        return self._config.language
    
    def get_target_word_count(self) -> int:
        """获取目标字数"""
        return self._config.target_word_count
    
    def get_chapters_per_arc(self) -> int:
        """获取每段章节数"""
        return self._config.chapters_per_arc
    
    def get_chapter_word_count_min(self) -> int:
        """获取章节最少字数"""
        return self._config.word_count_min
    
    def get_chapter_word_count_max(self) -> int:
        """获取章节最多字数"""
        return self._config.word_count_max
    
    def get_auto_novel_chapter_word_count(self) -> int:
        """获取自动写小说章节字数"""
        return self._config.auto_novel_chapter_word_count
    
    def update_config(self, **kwargs):
        """更新配置"""
        for key, value in kwargs.items():
            if hasattr(self._config, key):
                setattr(self._config, key, value)
    
    def load_from_file(self, file_path: str):
        """从文件加载配置"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
                for key, value in config_data.items():
                    if hasattr(self._config, key):
                        setattr(self._config, key, value)
        except Exception as e:
            print(f"加载配置文件失败: {e}")
    
    def save_to_file(self, file_path: str):
        """保存配置到文件"""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(self._config.to_dict(), f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存配置文件失败: {e}")


# 全局配置管理器实例
_config_manager = ConfigManager()


def get_config_manager() -> ConfigManager:
    """获取配置管理器实例"""
    return _config_manager


def get_default_novel_config() -> Dict[str, Any]:
    """获取默认小说配置（便捷函数）"""
    return _config_manager.get_default_novel_config()


def get_language() -> str:
    """获取默认语言（便捷函数）"""
    return _config_manager.get_language()


def get_target_word_count() -> int:
    """获取目标字数（便捷函数）"""
    return _config_manager.get_target_word_count()


def get_chapters_per_arc() -> int:
    """获取每段章节数（便捷函数）"""
    return _config_manager.get_chapters_per_arc()


def get_chapter_word_count_min() -> int:
    """获取章节最少字数（便捷函数）"""
    return _config_manager.get_chapter_word_count_min()


def get_chapter_word_count_max() -> int:
    """获取章节最多字数（便捷函数）"""
    return _config_manager.get_chapter_word_count_max()


def get_auto_novel_chapter_word_count() -> int:
    """获取自动写小说章节字数（便捷函数）"""
    return _config_manager.get_auto_novel_chapter_word_count() 