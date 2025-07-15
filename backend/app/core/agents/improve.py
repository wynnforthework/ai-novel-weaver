from .base import BaseAgent
from ...services.llm_service import LLMService
from typing import List

class GenericImproveAgent(BaseAgent):
    """
    Rewrites a chapter based on feedback from validators.
    """
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service

    def execute(self, original_content: str, summary: str, feedback: List[str], language: str, word_count_min: int, word_count_max: int) -> str:
        """
        Improves the chapter content based on a list of feedback points.
        """
        print("Executing GenericImproveAgent...")
        
        feedback_str = "\n".join(f"- {f}" for f in feedback)
        
        word_count_instruction = f"The revised chapter should be between {word_count_min} and {word_count_max} words long. THIS IS MANDATORY."
        if word_count_min == word_count_max:
            word_count_instruction = f"The revised chapter should be exactly {word_count_min} words long. THIS IS MANDATORY."
        elif not word_count_max:
             word_count_instruction = f"The revised chapter should be at least {word_count_min} words long. THIS IS MANDATORY."

        # 尝试最多3次生成符合字数要求的内容
        max_attempts = 3
        for attempt in range(max_attempts):
            prompt = f"""
You are a master editor for a novelist AI. Your task is to rewrite a chapter to fix several issues identified by validator agents.

**CRITICAL WORD COUNT REQUIREMENT:**
{word_count_instruction}
For Chinese text, count each Chinese character as one word.
If the content is too short, add more descriptions, dialogue, and narrative details.
If the content is too long, be more concise while maintaining quality.

**Your Instructions:**
1. Adhere strictly to the feedback provided. Do not introduce new plot points unless required by the feedback.
2. The revised chapter must still follow the original Chapter Summary.
3. The language for the revised chapter must be: {language}.
4. ENSURE THE REVISED CONTENT IS BETWEEN {word_count_min} AND {word_count_max} WORDS.

### Original Chapter Summary (Must be followed) ###
---
{summary}
---

### Original Chapter Text (To be revised) ###
---
{original_content}
---

### Required Fixes (Must be addressed) ###
---
{feedback_str}
---

**REMINDER:** The revised chapter content must be exactly between {word_count_min} and {word_count_max} words. Count carefully!

### Revised Chapter Content ({language}) ###
Now, provide the full, revised version of the chapter content that addresses all the required fixes.
"""

            improved_content = self.llm_service.generate_text(
                prompt, 
                max_tokens=max(word_count_max * 2, 4000)
            )
            
            # 验证生成的内容字数
            word_count = len(improved_content.replace(' ', '').replace('\n', '').replace('\r', ''))
            
            print(f"Generated improved content word count: {word_count} (target: {word_count_min}-{word_count_max})")
            
            # 检查字数是否在范围内
            if word_count_min <= word_count <= word_count_max:
                print(f"✅ Word count is within range on attempt {attempt + 1}")
                return improved_content
            else:
                print(f"⚠️ Word count {word_count} is outside range {word_count_min}-{word_count_max}, attempt {attempt + 1}")
                if attempt < max_attempts - 1:
                    print("Retrying with adjusted feedback...")
                    # 根据字数调整下一次的反馈
                    if word_count < word_count_min:
                        feedback.append(f"The content is too short ({word_count} words). Please expand with more descriptions, dialogue, and details to reach at least {word_count_min} words.")
                    else:
                        feedback.append(f"The content is too long ({word_count} words). Please make it more concise to stay within {word_count_max} words.")
                    feedback_str = "\n".join(f"- {f}" for f in feedback)
                    continue
                else:
                    print(f"⚠️ Final attempt failed, returning content with {word_count} words")
                    return improved_content
        
        print("Generated improved content.")
        
        return improved_content 