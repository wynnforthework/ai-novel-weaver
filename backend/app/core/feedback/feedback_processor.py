"""
用户反馈处理模块，用于整合用户反馈到创作过程中
"""
from typing import Dict, List, Any, Optional
import logging
import json
from ...services.llm_service import LLMService

logger = logging.getLogger(__name__)

class FeedbackProcessor:
    """
    用户反馈处理器，负责分析用户反馈并将其整合到创作过程中。
    """
    
    def __init__(self, llm_service: LLMService):
        """初始化反馈处理器"""
        self.llm_service = llm_service
    
    def process_chapter_feedback(self, chapter_content: str, feedback: str) -> Dict[str, Any]:
        """
        处理用户对章节的反馈
        
        Args:
            chapter_content: 章节内容
            feedback: 用户反馈
            
        Returns:
            处理结果，包含结构化的改进建议
        """
        logger.info("Processing user feedback for chapter")
        
        # 构建提示
        prompt = f"""
你是一位专业的小说编辑，负责分析用户反馈并提供具体的改进建议。请仔细阅读以下章节内容和用户反馈，然后提供结构化的改进建议。

**章节内容:**
---
{chapter_content[:2000]}... (内容可能被截断)
---

**用户反馈:**
---
{feedback}
---

请分析用户反馈，并提供具体的改进建议。你的分析应该包括：

1. 用户反馈的主要关注点
2. 章节的优点和不足
3. 具体的改进建议，包括：
   - 情节调整
   - 人物塑造
   - 场景描写
   - 对话优化
   - 语言风格
   - 节奏控制

请以JSON格式返回你的分析结果，格式如下：
{{
  "feedback_summary": "用户反馈的简要总结",
  "strengths": ["优点1", "优点2", ...],
  "weaknesses": ["不足1", "不足2", ...],
  "improvement_suggestions": [
    {{
      "aspect": "情节/人物/场景/对话/语言/节奏",
      "suggestion": "具体的改进建议",
      "priority": 1-5（优先级，1最高）
    }},
    ...
  ]
}}
"""
        
        # 调用LLM进行分析
        response_str = self.llm_service.generate_text(
            prompt,
            model="openai/gpt-4o",
            max_tokens=2000
        )
        
        try:
            # 解析分析结果
            analysis = json.loads(response_str)
            return analysis
        except json.JSONDecodeError:
            logger.error(f"Error parsing feedback analysis: {response_str}")
            return {
                "feedback_summary": "反馈分析失败",
                "strengths": [],
                "weaknesses": [],
                "improvement_suggestions": [
                    {
                        "aspect": "系统",
                        "suggestion": "反馈分析失败，请手动检查用户反馈。",
                        "priority": 1
                    }
                ]
            }
    
    def process_novel_feedback(self, novel_summary: str, feedback: str) -> Dict[str, Any]:
        """
        处理用户对整本小说的反馈
        
        Args:
            novel_summary: 小说摘要
            feedback: 用户反馈
            
        Returns:
            处理结果，包含结构化的改进建议
        """
        logger.info("Processing user feedback for novel")
        
        # 构建提示
        prompt = f"""
你是一位专业的小说编辑，负责分析用户对整本小说的反馈并提供具体的改进建议。请仔细阅读以下小说摘要和用户反馈，然后提供结构化的改进建议。

**小说摘要:**
---
{novel_summary}
---

**用户反馈:**
---
{feedback}
---

请分析用户反馈，并提供具体的改进建议。你的分析应该包括：

1. 用户反馈的主要关注点
2. 小说的优点和不足
3. 具体的改进建议，包括：
   - 整体结构
   - 情节发展
   - 人物塑造
   - 世界设定
   - 主题探索
   - 写作风格

请以JSON格式返回你的分析结果，格式如下：
{{
  "feedback_summary": "用户反馈的简要总结",
  "strengths": ["优点1", "优点2", ...],
  "weaknesses": ["不足1", "不足2", ...],
  "improvement_suggestions": [
    {{
      "aspect": "结构/情节/人物/世界/主题/风格",
      "suggestion": "具体的改进建议",
      "priority": 1-5（优先级，1最高）
    }},
    ...
  ],
  "long_term_recommendations": ["长期改进建议1", "长期改进建议2", ...]
}}
"""
        
        # 调用LLM进行分析
        response_str = self.llm_service.generate_text(
            prompt,
            model="openai/gpt-4o",
            max_tokens=2000
        )
        
        try:
            # 解析分析结果
            analysis = json.loads(response_str)
            return analysis
        except json.JSONDecodeError:
            logger.error(f"Error parsing novel feedback analysis: {response_str}")
            return {
                "feedback_summary": "反馈分析失败",
                "strengths": [],
                "weaknesses": [],
                "improvement_suggestions": [
                    {
                        "aspect": "系统",
                        "suggestion": "反馈分析失败，请手动检查用户反馈。",
                        "priority": 1
                    }
                ],
                "long_term_recommendations": []
            }
    
    def generate_learning_points(self, feedback_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        从反馈历史中生成学习要点
        
        Args:
            feedback_history: 反馈历史列表
            
        Returns:
            学习要点
        """
        logger.info("Generating learning points from feedback history")
        
        if not feedback_history:
            return {
                "learning_points": [],
                "recurring_issues": [],
                "improvement_trends": []
            }
        
        # 提取所有反馈摘要和改进建议
        all_summaries = []
        all_suggestions = []
        
        for feedback in feedback_history:
            if "feedback_summary" in feedback:
                all_summaries.append(feedback["feedback_summary"])
            
            if "improvement_suggestions" in feedback:
                for suggestion in feedback["improvement_suggestions"]:
                    if "suggestion" in suggestion:
                        all_suggestions.append(suggestion["suggestion"])
        
        # 构建提示
        prompt = f"""
你是一位专业的小说编辑和写作教练，负责从反馈历史中提取学习要点。请分析以下反馈历史，并提供结构化的学习要点。

**反馈摘要:**
---
{json.dumps(all_summaries, ensure_ascii=False, indent=2)}
---

**改进建议:**
---
{json.dumps(all_suggestions, ensure_ascii=False, indent=2)}
---

请分析这些反馈和建议，并提取以下信息：

1. 关键学习要点：从反馈中提取的核心学习要点
2. 反复出现的问题：多次出现在反馈中的问题
3. 改进趋势：随时间推移的改进趋势
4. 写作建议：基于反馈历史的具体写作建议

请以JSON格式返回你的分析结果，格式如下：
{{
  "learning_points": ["学习要点1", "学习要点2", ...],
  "recurring_issues": ["反复问题1", "反复问题2", ...],
  "improvement_trends": ["改进趋势1", "改进趋势2", ...],
  "writing_recommendations": ["写作建议1", "写作建议2", ...]
}}
"""
        
        # 调用LLM进行分析
        response_str = self.llm_service.generate_text(
            prompt,
            model="openai/gpt-4o",
            max_tokens=2000
        )
        
        try:
            # 解析分析结果
            analysis = json.loads(response_str)
            return analysis
        except json.JSONDecodeError:
            logger.error(f"Error parsing learning points: {response_str}")
            return {
                "learning_points": [],
                "recurring_issues": [],
                "improvement_trends": [],
                "writing_recommendations": []
            }
    
    def integrate_feedback_into_prompt(self, base_prompt: str, feedback_analysis: Dict[str, Any]) -> str:
        """
        将反馈分析整合到提示中
        
        Args:
            base_prompt: 基础提示
            feedback_analysis: 反馈分析结果
            
        Returns:
            整合了反馈的提示
        """
        logger.info("Integrating feedback into prompt")
        
        # 提取改进建议
        improvement_suggestions = []
        if "improvement_suggestions" in feedback_analysis:
            for suggestion in feedback_analysis["improvement_suggestions"]:
                if "aspect" in suggestion and "suggestion" in suggestion:
                    improvement_suggestions.append(f"- {suggestion['aspect']}: {suggestion['suggestion']}")
        
        # 提取优点
        strengths = feedback_analysis.get("strengths", [])
        
        # 构建反馈部分
        feedback_section = """
**基于用户反馈的改进指导:**

需要改进的方面:
{}

需要保持的优点:
{}
""".format(
            "\n".join(improvement_suggestions) if improvement_suggestions else "无具体改进建议",
            "\n".join(f"- {strength}" for strength in strengths) if strengths else "无具体优点提及"
        )
        
        # 将反馈部分插入到提示中
        # 寻找合适的插入点，通常是在指导原则之后，正文内容之前
        insertion_markers = [
            "**创作指导原则:**",
            "**指导原则:**",
            "**Your Instructions:**",
            "**Instructions:**"
        ]
        
        for marker in insertion_markers:
            if marker in base_prompt:
                parts = base_prompt.split(marker, 1)
                return parts[0] + marker + feedback_section + parts[1]
        
        # 如果没有找到合适的插入点，直接添加到提示的开头
        return feedback_section + "\n\n" + base_prompt
