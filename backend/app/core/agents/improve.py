from .base import BaseAgent
from app.services.llm_service import LLMService
from typing import List

class GenericImproveAgent(BaseAgent):
    """
    Rewrites a chapter based on feedback from validators.
    """
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service

    def execute(self, original_content: str, summary: str, feedback: List[str]) -> str:
        """
        Improves the chapter content based on a list of feedback points.

        Args:
            original_content: The original text of the chapter that failed validation.
            summary: The chapter's summary, to keep the revision on track.
            feedback: A list of reasons why the chapter failed validation.

        Returns:
            A new, improved version of the chapter content.
        """
        print("Executing GenericImproveAgent...")
        
        feedback_str = "\n".join(f"- {f}" for f in feedback)

        prompt = f"""
You are a master editor for a novelist AI. Your task is to rewrite a chapter to fix several issues identified by validator agents.
Adhere strictly to the feedback provided. Do not introduce new plot points unless required by the feedback.
The revised chapter must still follow the original Chapter Summary.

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

### Revised Chapter Content ###
Now, provide the full, revised version of the chapter content that addresses all the required fixes.
"""

        improved_content = self.llm_service.generate_text(prompt, max_tokens=2000)
        
        print("Generated improved content.")
        
        return improved_content 