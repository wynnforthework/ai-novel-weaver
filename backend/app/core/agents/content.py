from .base import BaseAgent
from ...services.llm_service import LLMService
import json

class ContentAgent(BaseAgent):
    """
    An agent responsible for generating the main content of a chapter
    based on a summary and broader context.
    """

    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service

    def execute(self, summary: str, context: str, language: str, word_count_min: int, word_count_max: int, existing_title: str | None) -> str:
        """
        Generates the chapter's main content.

        Returns:
            A JSON string containing 'title', 'summary', and 'content'.
        """
        prompt = f"""
You are a master storyteller tasked with writing a chapter for a novel.

**Your Instructions:**

1.  **Analyze the context:** Read the provided "BROADER CONTEXT" to understand the story's flow, characters, and recent events.
2.  **Follow the summary:** The "CHAPTER SUMMARY" is your primary guide for this chapter's plot. Adhere to it closely.
3.  **Language and Word Count:** Write the chapter in {language}. The word count should be between {word_count_min} and {word_count_max} words.
4.  **Generate a Title:**
    - If an "EXISTING TITLE" is provided, use it.
    - If "EXISTING TITLE" is empty or null, create a compelling and relevant title for this chapter.
5.  **Generate a Summary:** Create a concise, one-paragraph summary for the chapter you are about to write. This should serve as a good synopsis of the chapter's events.
6.  **Write the Content:** Write the full chapter content based on all the above.
7.  **Format the Output:** You MUST respond with a single, valid JSON object. This object must have three keys:
    - `title`: The chapter title (string).
    - `summary`: The one-paragraph chapter summary (string).
    - `content`: The full chapter text (string).

**BROADER CONTEXT:**
---
{context}
---

**EXISTING TITLE:**
---
{existing_title or "N/A"}
---

**CHAPTER SUMMARY / INSTRUCTIONS:**
---
{summary}
---

Now, begin your work. Remember to return only the JSON object.
"""

        response_str = self.llm_service.generate_text(
            prompt,
            model="openai/gpt-4o",
            max_tokens=word_count_max + 500  # Add buffer for JSON structure and summary
        )
        return response_str 