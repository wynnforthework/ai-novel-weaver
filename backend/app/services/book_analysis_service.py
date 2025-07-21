"""
拆书分析服务
"""

import logging
import os
import tempfile
from typing import Dict, Any, Optional
from datetime import datetime
import json

from ..core.book_analyzer import BookAnalyzer, BookAnalysisResult
from ..services.llm_service import LLMService
from ..db.session import SessionLocal
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

class BookAnalysisService:
    """拆书分析服务"""
    
    def __init__(self):
        from ..services.llm_service import get_llm_service_with_settings
        self.llm_service = get_llm_service_with_settings()
        self.analyzer = BookAnalyzer(self.llm_service)
        self.logger = logging.getLogger(__name__)
    
    async def analyze_uploaded_book(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        """
        分析上传的小说文件
        
        Args:
            file_content: 文件内容
            filename: 文件名
            
        Returns:
            分析结果字典
        """
        try:
            # 解码文件内容
            text_content = self._decode_file_content(file_content, filename)
            
            # 执行分析
            analysis_result = await self.analyzer.analyze_book(text_content, filename)
            
            # 保存分析结果到数据库
            analysis_id = await self._save_analysis_result(analysis_result)
            
            # 转换为可序列化的字典
            result_dict = self._convert_result_to_dict(analysis_result)
            result_dict['analysis_id'] = analysis_id
            
            self.logger.info(f"拆书分析完成: {filename}, ID: {analysis_id}")
            return {
                'success': True,
                'data': result_dict,
                'message': '拆书分析完成'
            }
            
        except Exception as e:
            self.logger.error(f"拆书分析失败: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': '拆书分析失败'
            }
    
    def _decode_file_content(self, file_content: bytes, filename: str) -> str:
        """解码文件内容"""
        # 尝试不同的编码
        encodings = ['utf-8', 'gbk', 'gb2312', 'big5', 'utf-16']
        
        for encoding in encodings:
            try:
                return file_content.decode(encoding)
            except UnicodeDecodeError:
                continue
        
        # 如果所有编码都失败，使用错误处理
        return file_content.decode('utf-8', errors='ignore')
    
    async def _save_analysis_result(self, result: BookAnalysisResult) -> int:
        """保存分析结果到数据库"""
        try:
            # 这里应该保存到数据库，暂时返回一个模拟ID
            # TODO: 实现数据库保存逻辑
            return hash(result.title + str(datetime.now())) % 1000000
        except Exception as e:
            self.logger.error(f"保存分析结果失败: {e}")
            return 0
    
    def _convert_result_to_dict(self, result: BookAnalysisResult) -> Dict[str, Any]:
        """将分析结果转换为可序列化的字典"""
        def convert_dataclass(obj):
            if hasattr(obj, '__dataclass_fields__'):
                return {k: convert_dataclass(v) for k, v in obj.__dict__.items()}
            elif isinstance(obj, list):
                return [convert_dataclass(item) for item in obj]
            elif isinstance(obj, dict):
                return {k: convert_dataclass(v) for k, v in obj.items()}
            elif hasattr(obj, 'value'):  # Enum
                return obj.value
            else:
                return obj
        
        return convert_dataclass(result)
    
    async def get_analysis_result(self, analysis_id: int) -> Optional[Dict[str, Any]]:
        """获取分析结果"""
        try:
            # TODO: 从数据库获取分析结果
            # 暂时返回None
            return None
        except Exception as e:
            self.logger.error(f"获取分析结果失败: {e}")
            return None
    
    async def list_analysis_results(self, limit: int = 20, offset: int = 0) -> Dict[str, Any]:
        """列出分析结果"""
        try:
            # TODO: 从数据库获取分析结果列表
            # 暂时返回空列表
            return {
                'success': True,
                'data': {
                    'results': [],
                    'total': 0,
                    'limit': limit,
                    'offset': offset
                }
            }
        except Exception as e:
            self.logger.error(f"获取分析结果列表失败: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': '获取分析结果列表失败'
            }
    
    async def search_plot_segments(self, query: str, tags: Optional[list] = None) -> Dict[str, Any]:
        """搜索情节片段"""
        try:
            # TODO: 实现情节片段搜索
            return {
                'success': True,
                'data': {
                    'segments': [],
                    'total': 0,
                    'query': query,
                    'tags': tags or []
                }
            }
        except Exception as e:
            self.logger.error(f"搜索情节片段失败: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': '搜索情节片段失败'
            }