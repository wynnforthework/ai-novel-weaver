from typing import Dict, List, Any, Optional, Tuple
import logging
import json
from ...db.models.novel import Novel, Volume, Arc, Chapter
from ..agents.analysis import NovelAnalysisAgent
from ..agents.improve import GenericImproveAgent
from ...services.llm_service import LLMService

logger = logging.getLogger(__name__)

class QualityController:
    """
    质量控制器，负责自动评估和改进小说内容的质量。
    实现自动的质量检查点和改进建议系统。
    """
    
    def __init__(self, llm_service: LLMService):
        """初始化质量控制器"""
        self.llm_service = llm_service
        self.analysis_agent = NovelAnalysisAgent(llm_service)
        self.improve_agent = GenericImproveAgent(llm_service)
        
        # 质量评估阈值
        self.quality_thresholds = {
            "plot_coherence": 7.0,
            "scene_relevance": 7.0,
            "world_consistency": 8.0,
            "plot_progression": 7.0,
            "character_arc": 7.0,
            "thematic_depth": 6.0,
            "timeline_consistency": 8.0,
            "character_voice_consistency": 7.5,
            "emotional_resonance": 7.0,
            "reader_engagement": 7.5
        }
    
    def evaluate_chapter(self, chapter: Chapter, context: Dict) -> Dict:
        """
        评估单个章节的质量
        
        Args:
            chapter: 章节对象
            context: 上下文信息
            
        Returns:
            评估结果和改进建议
        """
        logger.info(f"Evaluating chapter quality: {chapter.title}")
        
        # 构建评估提示
        prompt = f"""
你是一位专业的小说编辑，负责评估章节质量并提供具体的改进建议。请对以下章节进行全面评估，并给出详细的改进建议。

**章节标题:** {chapter.title}
**章节摘要:** {chapter.summary}

**章节内容:**
---
{chapter.content}
---

**上下文信息:**
---
{json.dumps(context, ensure_ascii=False)}
---

请从以下几个方面评估章节质量，并为每个方面打分（1-10分）:

1. **情节连贯性:** 章节情节是否合理、连贯，与前文是否一致
2. **场景相关性:** 场景是否服务于情节推进或人物发展
3. **世界设定一致性:** 世界规则是否一致，与已建立的设定是否冲突
4. **情节节奏:** 节奏是否适当，紧张与舒缓是否平衡
5. **人物塑造:** 人物言行是否符合其性格，是否有发展
6. **情感共鸣:** 是否能引起读者的情感投入
7. **读者吸引力:** 是否有足够的悬念和吸引力

对于每个评分低于7分的方面，请提供具体的改进建议。

请以JSON格式返回评估结果，格式如下:
{{
  "plot_coherence": {{"score": 8, "comments": "情节连贯，但...", "suggestions": ["建议1", "建议2"]}},
  "scene_relevance": {{"score": 7, "comments": "场景设计合理，但...", "suggestions": ["建议1", "建议2"]}},
  ...
}}
"""
        
        # 调用LLM进行评估
        response_str = self.llm_service.generate_text(
            prompt,
            model="openai/gpt-4o",
            max_tokens=2000
        )
        
        try:
            # 解析评估结果
            evaluation = json.loads(response_str)
            
            # 生成改进建议列表
            improvement_suggestions = []
            for aspect, data in evaluation.items():
                if data.get("score", 10) < 7:
                    for suggestion in data.get("suggestions", []):
                        improvement_suggestions.append(f"[{aspect}] {suggestion}")
            
            return {
                "evaluation": evaluation,
                "improvement_suggestions": improvement_suggestions,
                "needs_improvement": len(improvement_suggestions) > 0
            }
        except json.JSONDecodeError:
            logger.error(f"Error parsing evaluation result: {response_str}")
            return {
                "evaluation": {},
                "improvement_suggestions": ["评估结果解析失败，请手动检查章节质量。"],
                "needs_improvement": True
            }
    
    def evaluate_novel(self, novel: Novel) -> Dict:
        """
        评估整本小说的质量
        
        Args:
            novel: 小说对象
            
        Returns:
            评估结果和改进建议
        """
        logger.info(f"Evaluating novel quality: {novel.title}")
        
        # 使用NovelAnalysisAgent分析小说质量
        analysis_result = self.analysis_agent.execute(novel)
        
        # 解析分析结果，生成改进建议
        improvement_areas = []
        for aspect, analysis in analysis_result.items():
            # 提取分析中的问题点
            # 注意：这里假设分析结果是文本形式，实际实现可能需要更复杂的解析
            if "问题" in analysis or "缺陷" in analysis or "不足" in analysis or "建议" in analysis:
                improvement_areas.append({
                    "aspect": aspect,
                    "analysis": analysis,
                    "priority": self._determine_priority(aspect)
                })
        
        # 按优先级排序
        improvement_areas.sort(key=lambda x: x["priority"])
        
        return {
            "analysis": analysis_result,
            "improvement_areas": improvement_areas,
            "needs_improvement": len(improvement_areas) > 0
        }
    
    def improve_chapter(self, chapter: Chapter, suggestions: List[str], language: str, word_count_min: int, word_count_max: int) -> str:
        """
        根据建议改进章节
        
        Args:
            chapter: 章节对象
            suggestions: 改进建议列表
            language: 语言
            word_count_min: 最小字数
            word_count_max: 最大字数
            
        Returns:
            改进后的章节内容
        """
        logger.info(f"Improving chapter based on suggestions: {chapter.title}")
        
        # 使用GenericImproveAgent改进章节内容
        improved_content = self.improve_agent.execute(
            chapter.content, 
            chapter.summary, 
            suggestions, 
            language, 
            word_count_min, 
            word_count_max
        )
        
        return improved_content
    
    def auto_improve_chapter(self, chapter: Chapter, context: Dict, language: str, word_count_min: int, word_count_max: int) -> Dict:
        """
        自动评估并改进章节
        
        Args:
            chapter: 章节对象
            context: 上下文信息
            language: 语言
            word_count_min: 最小字数
            word_count_max: 最大字数
            
        Returns:
            改进结果
        """
        logger.info(f"Auto-improving chapter: {chapter.title}")
        
        # 步骤1: 评估章节质量
        evaluation = self.evaluate_chapter(chapter, context)
        
        # 如果不需要改进，直接返回原内容
        if not evaluation["needs_improvement"]:
            return {
                "improved": False,
                "content": chapter.content,
                "evaluation": evaluation["evaluation"],
                "message": "章节质量良好，无需改进。"
            }
        
        # 步骤2: 根据建议改进章节
        improved_content = self.improve_chapter(
            chapter,
            evaluation["improvement_suggestions"],
            language,
            word_count_min,
            word_count_max
        )
        
        # 步骤3: 再次评估改进后的章节
        # 创建一个临时章节对象
        improved_chapter = type('obj', (object,), {
            'id': chapter.id,
            'title': chapter.title,
            'summary': chapter.summary,
            'content': improved_content
        })
        
        re_evaluation = self.evaluate_chapter(improved_chapter, context)
        
        return {
            "improved": True,
            "content": improved_content,
            "original_evaluation": evaluation["evaluation"],
            "improved_evaluation": re_evaluation["evaluation"],
            "suggestions_applied": evaluation["improvement_suggestions"],
            "remaining_issues": re_evaluation["improvement_suggestions"]
        }
    
    def _determine_priority(self, aspect: str) -> int:
        """
        确定问题的优先级
        
        Args:
            aspect: 问题方面
            
        Returns:
            优先级（数字越小优先级越高）
        """
        # 优先级映射
        priority_map = {
            "plot_coherence": 1,
            "timeline_consistency": 2,
            "world_consistency": 3,
            "character_voice_consistency": 4,
            "plot_progression": 5,
            "character_arc": 6,
            "scene_relevance": 7,
            "emotional_resonance": 8,
            "thematic_depth": 9,
            "reader_engagement": 10
        }
        
        return priority_map.get(aspect, 100)  # 未知方面给予最低优先级
