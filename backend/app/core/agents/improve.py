from .base import BaseAgent
from ...services.llm_service import LLMService
from typing import List, Optional

class ImproveAgent(BaseAgent):
    """
    改进Agent：负责根据反馈改进章节内容
    """
    
    def execute(self, original_content: str, summary: str, feedback: List[str], language: str, word_count_min: int, word_count_max: Optional[int] = None) -> str:
        """
        执行改进任务
        
        Args:
            original_content: 原始内容
            summary: 章节摘要
            feedback: 反馈列表
            language: 语言
            word_count_min: 最小字数
            word_count_max: 最大字数（可选）
        
        Returns:
            改进后的内容
        """
        # 构建字数要求
        if word_count_max and word_count_max > word_count_min:
            word_count_instruction = f"The revised chapter should be between {word_count_min} and {word_count_max} words long. THIS IS MANDATORY."
        else:
            word_count_instruction = f"The revised chapter should be at least {word_count_min} words long. THIS IS MANDATORY."
        
        # 构建反馈字符串
        feedback_str = "\n".join([f"- {fb}" for fb in feedback])
        
        prompt = f"""
You are a skilled editor and writing coach. Your task is to improve the following chapter content based on the provided feedback.

**Original Summary:** {summary}

**Feedback to Address:**
{feedback_str}

**Original Content:**
{original_content}

**Instructions:**
1. Carefully read the original content and understand its narrative flow.
2. Address each point in the feedback systematically.
3. Maintain the overall story structure and character consistency.
4. Ensure the improved content is engaging and well-written.
5. Preserve the original writing style and tone.
6. {word_count_instruction}

**Language:** {language}

Please provide the improved chapter content that addresses all the feedback points while maintaining high quality writing standards.

**IMPORTANT:** Only return the improved chapter content. Do not include any explanations, notes, or additional text.
"""
        
        # 设置最大token数
        max_tokens = max(word_count_min * 2, 4000) if word_count_max is None else max(word_count_max * 2, 4000)
        
        response = self.llm_service.generate_text(
            prompt=prompt,
            max_tokens=max_tokens
        )
        
        # 检查字数
        from ..utils.word_count import count_words
        word_count = count_words(response)
        print(f"Generated improved content word count: {word_count} (target: {word_count_min}+)")
        
        # 验证字数符合要求
        if word_count >= word_count_min:
            if word_count_max is None or word_count <= word_count_max:
                return response
        
        # 如果字数不符合要求，返回原内容并记录警告
        print(f"Warning: Generated content word count ({word_count}) does not meet requirements. Returning original content.")
        return original_content 