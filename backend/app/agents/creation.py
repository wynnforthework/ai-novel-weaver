"""
创作类代理模块
负责内容生成和改进任务
"""
from typing import Dict, Any, Optional, List
from .base import BaseAgent, AgentResult, AgentContext, AgentType
from ..services.llm_service import LLMService, TaskType
import logging

logger = logging.getLogger(__name__)

class SummaryAgent(BaseAgent):
    """章节摘要生成代理"""
    
    def __init__(self, llm_service: LLMService):
        super().__init__(
            agent_type=AgentType.CREATION,
            name="SummaryAgent"
        )
        self.llm_service = llm_service
    
    async def execute(self, context: AgentContext, **kwargs) -> AgentResult:
        """生成章节摘要"""
        try:
            # 从上下文获取必要信息
            additional_context = context.additional_context or {}
            novel_info = additional_context.get('novel_info', {})
            arc_outline = additional_context.get('arc_outline', {})
            chapter_position = additional_context.get('chapter_position', 1)
            previous_summaries = additional_context.get('previous_summaries', [])
            
            # 构建提示词
            prompt = self._build_summary_prompt(
                novel_info, arc_outline, chapter_position, previous_summaries
            )
            
            # 使用情节发展任务类型生成摘要
            response = self.llm_service.generate_text(
                prompt, 
                task_type=TaskType.PLOT_DEVELOPMENT
            )
            
            # 解析响应
            summary_data = self._parse_summary_response(response)
            
            return AgentResult(
                success=True,
                content=summary_data,
                feedback="章节摘要生成成功"
            )
            
        except Exception as e:
            logger.error(f"SummaryAgent执行失败: {str(e)}")
            return AgentResult(
                success=False,
                content=None,
                feedback=f"章节摘要生成失败: {str(e)}"
            )
    
    def _build_summary_prompt(self, novel_info: Dict, arc_outline: Dict, 
                            chapter_position: int, previous_summaries: List) -> str:
        """构建摘要生成提示词"""
        prompt = f"""
作为专业的小说编辑，请为以下小说生成第{chapter_position}章的详细摘要。

小说信息：
- 标题：{novel_info.get('title', '未知')}
- 类型：{novel_info.get('genre', '未知')}
- 主要角色：{novel_info.get('main_characters', '未知')}
- 核心冲突：{novel_info.get('central_conflict', '未知')}

当前弧线大纲：
{arc_outline.get('content', '无大纲信息')}

前面章节摘要：
{self._format_previous_summaries(previous_summaries)}

请生成一个结构化的章节摘要，包含以下要素：
1. 章节标题建议
2. 主要情节发展（3-5个关键情节点）
3. 人物发展和情感变化
4. 冲突推进和紧张点
5. 与前后章节的连接点
6. 预期字数范围

请以JSON格式返回，格式如下：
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
    "word_count_range": "预期字数范围"
}}
"""
        return prompt
    
    def _format_previous_summaries(self, summaries: List) -> str:
        """格式化前面章节的摘要"""
        if not summaries:
            return "这是第一章"
        
        formatted = []
        for i, summary in enumerate(summaries, 1):
            formatted.append(f"第{i}章摘要：{summary}")
        
        return "\n".join(formatted)
    
    def _parse_summary_response(self, response: str) -> Dict[str, Any]:
        """解析摘要响应"""
        try:
            # 使用现有的JSON解析工具
            from ..utils.json_utils import extract_json_from_string
            summary_data = extract_json_from_string(response)
            
            # 验证必要字段
            required_fields = ['chapter_title', 'plot_points', 'character_development']
            for field in required_fields:
                if summary_data and field not in summary_data:
                    raise ValueError(f"缺少必要字段: {field}")
            
            return summary_data or {}
            
        except Exception as e:
            logger.error(f"解析摘要响应失败: {str(e)}")
            # 返回默认结构
            return {
                "chapter_title": "未命名章节",
                "plot_points": ["情节发展"],
                "character_development": {},
                "conflict_progression": "冲突继续发展",
                "tension_points": [],
                "connections": {
                    "previous_chapter": "",
                    "next_chapter": ""
                },
                "word_count_range": "2000-3000字"
            }


class ContentAgent(BaseAgent):
    """章节内容生成代理"""
    
    def __init__(self, llm_service: LLMService):
        super().__init__(
            agent_type=AgentType.CREATION,
            name="ContentAgent"
        )
        self.llm_service = llm_service
    
    async def execute(self, context: AgentContext, **kwargs) -> AgentResult:
        """生成章节内容"""
        try:
            # 从上下文获取信息
            additional_context = context.additional_context or {}
            chapter_summary = additional_context.get('chapter_summary', {})
            novel_info = additional_context.get('novel_info', {})
            writing_style = additional_context.get('writing_style', {})
            previous_content = additional_context.get('previous_content', '')
            
            # 构建内容生成提示词
            prompt = self._build_content_prompt(
                chapter_summary, novel_info, writing_style, previous_content
            )
            
            # 使用创意写作任务类型生成内容
            response = self.llm_service.generate_text(
                prompt, 
                task_type=TaskType.CREATIVE_WRITING
            )
            
            # 处理生成的内容
            content_data = self._process_content_response(response, chapter_summary)
            
            return AgentResult(
                success=True,
                content=content_data,
                feedback="章节内容生成成功"
            )
            
        except Exception as e:
            logger.error(f"ContentAgent执行失败: {str(e)}")
            return AgentResult(
                success=False,
                content=None,
                feedback=f"章节内容生成失败: {str(e)}"
            )
    
    def _build_content_prompt(self, chapter_summary: Dict, novel_info: Dict,
                            writing_style: Dict, previous_content: str) -> str:
        """构建内容生成提示词"""
        prompt = f"""
作为专业小说作家，请根据以下摘要生成完整的章节内容。

小说信息：
- 标题：{novel_info.get('title', '未知')}
- 类型：{novel_info.get('genre', '未知')}
- 写作风格：{writing_style.get('style', '现代小说')}
- 叙述视角：{writing_style.get('perspective', '第三人称')}
- 语言风格：{writing_style.get('language_style', '现代白话')}

章节摘要：
- 标题：{chapter_summary.get('chapter_title', '未命名章节')}
- 情节点：{', '.join(chapter_summary.get('plot_points', []))}
- 人物发展：{chapter_summary.get('character_development', {})}
- 冲突推进：{chapter_summary.get('conflict_progression', '')}
- 紧张点：{', '.join(chapter_summary.get('tension_points', []))}

前文内容摘要：
{previous_content[:500] if previous_content else '这是开篇章节'}

写作要求：
1. 严格按照摘要中的情节点展开
2. 保持人物性格一致性
3. 注重情节的逻辑性和连贯性
4. 营造适当的氛围和紧张感
5. 字数控制在{chapter_summary.get('word_count_range', '2000-3000字')}

请生成完整的章节内容，包含对话、心理描写、环境描写等元素。
"""
        return prompt
    
    def _process_content_response(self, response: str, chapter_summary: Dict) -> Dict[str, Any]:
        """处理内容生成响应"""
        # 清理和格式化内容
        content = response.strip()
        
        # 计算字数
        word_count = len(content.replace(' ', '').replace('\n', ''))
        
        return {
            "title": chapter_summary.get('chapter_title', '未命名章节'),
            "content": content,
            "word_count": word_count,
            "summary": chapter_summary,
            "generation_timestamp": self._get_current_timestamp()
        }
    
    def _get_current_timestamp(self) -> str:
        """获取当前时间戳"""
        from datetime import datetime
        return datetime.now().isoformat()


class GenericImproveAgent(BaseAgent):
    """通用内容改进代理"""
    
    def __init__(self, llm_service: LLMService):
        super().__init__(
            agent_type=AgentType.CREATION,
            name="GenericImproveAgent"
        )
        self.llm_service = llm_service
    
    async def execute(self, context: AgentContext, **kwargs) -> AgentResult:
        """改进内容"""
        try:
            # 从上下文获取信息
            additional_context = context.additional_context or {}
            original_content = additional_context.get('original_content', '')
            improvement_focus = additional_context.get('improvement_focus', 'overall')
            quality_issues = additional_context.get('quality_issues', [])
            style_requirements = additional_context.get('style_requirements', {})
            
            if not original_content:
                raise ValueError("缺少原始内容")
            
            # 构建改进提示词
            prompt = self._build_improvement_prompt(
                original_content, improvement_focus, quality_issues, style_requirements
            )
            
            # 生成改进内容
            response = self.llm_service.generate_text(prompt)
            
            # 处理改进结果
            improvement_data = self._process_improvement_response(
                response, original_content, improvement_focus
            )
            
            return AgentResult(
                success=True,
                content=improvement_data,
                feedback="内容改进完成"
            )
            
        except Exception as e:
            logger.error(f"GenericImproveAgent执行失败: {str(e)}")
            return AgentResult(
                success=False,
                content=None,
                feedback=f"内容改进失败: {str(e)}"
            )
    
    def _build_improvement_prompt(self, original_content: str, focus: str,
                                quality_issues: List, style_requirements: Dict) -> str:
        """构建改进提示词"""
        focus_descriptions = {
            'overall': '整体质量提升',
            'dialogue': '对话改进',
            'description': '描写改进',
            'pacing': '节奏调整',
            'character': '人物塑造',
            'atmosphere': '氛围营造',
            'logic': '逻辑性改进'
        }
        
        prompt = f"""
作为专业的小说编辑，请对以下内容进行改进。

改进重点：{focus_descriptions.get(focus, focus)}

发现的质量问题：
{self._format_quality_issues(quality_issues)}

风格要求：
{self._format_style_requirements(style_requirements)}

原始内容：
{original_content}

改进要求：
1. 保持原有情节结构不变
2. 提升文字表达质量
3. 增强可读性和吸引力
4. 修正发现的问题
5. 符合指定的风格要求

请提供改进后的内容，并简要说明主要改进点。

请以JSON格式返回：
{{
    "improved_content": "改进后的内容",
    "improvement_summary": "主要改进点说明",
    "changes_made": ["具体改进1", "具体改进2", "具体改进3"]
}}
"""
        return prompt
    
    def _format_quality_issues(self, issues: List) -> str:
        """格式化质量问题"""
        if not issues:
            return "无特定问题"
        return "\n".join(f"- {issue}" for issue in issues)
    
    def _format_style_requirements(self, requirements: Dict) -> str:
        """格式化风格要求"""
        if not requirements:
            return "无特定要求"
        
        formatted = []
        for key, value in requirements.items():
            formatted.append(f"- {key}: {value}")
        return "\n".join(formatted)
    
    def _process_improvement_response(self, response: str, original_content: str,
                                    focus: str) -> Dict[str, Any]:
        """处理改进响应"""
        try:
            # 解析JSON响应
            from ..utils.json_utils import extract_json_from_string
            improvement_data = extract_json_from_string(response)
            
            # 验证必要字段
            if not improvement_data or 'improved_content' not in improvement_data:
                raise ValueError("缺少改进内容")
            
            # 计算改进统计
            original_length = len(original_content)
            improved_length = len(improvement_data['improved_content'])
            
            improvement_data.update({
                'original_length': original_length,
                'improved_length': improved_length,
                'length_change': improved_length - original_length,
                'improvement_focus': focus,
                'improvement_timestamp': self._get_current_timestamp()
            })
            
            return improvement_data
            
        except Exception as e:
            logger.error(f"解析改进响应失败: {str(e)}")
            # 返回原始内容作为fallback
            return {
                'improved_content': original_content,
                'improvement_summary': '改进失败，返回原始内容',
                'changes_made': [],
                'improvement_focus': focus,
                'improvement_timestamp': self._get_current_timestamp()
            }
    
    def _get_current_timestamp(self) -> str:
        """获取当前时间戳"""
        from datetime import datetime
        return datetime.now().isoformat() 