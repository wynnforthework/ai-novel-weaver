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
        
        word_count_instruction = f"The revised chapter should be between {word_count_min} and {word_count_max} words long."
        if word_count_min == word_count_max:
            word_count_instruction = f"The revised chapter should be exactly {word_count_min} words long."
        elif not word_count_max:
             word_count_instruction = f"The revised chapter should be at least {word_count_min} words long."

        prompt = f"""
You are a master editor for a novelist AI. Your task is to rewrite a chapter to fix several issues identified by validator agents.
Adhere strictly to the feedback provided. Do not introduce new plot points unless required by the feedback.
The revised chapter must still follow the original Chapter Summary.
The language for the revised chapter must be: {language}.
{word_count_instruction}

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

### Revised Chapter Content ({language}) ###
Now, provide the full, revised version of the chapter content that addresses all the required fixes.
"""

        improved_content = self.llm_service.generate_text(prompt, max_tokens=3000)
        
        print("Generated improved content.")
        
        return improved_content 