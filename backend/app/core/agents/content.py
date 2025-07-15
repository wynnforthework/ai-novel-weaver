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

    def execute_outline_only(self, summary: str, context: str, language: str, existing_title: str | None) -> str:
        """
        只生成章节大纲（标题和摘要），不生成正文内容。

        Returns:
            A JSON string containing 'title' and 'summary'.
        """
        prompt = f"""
You are a master storyteller tasked with creating a chapter outline for a novel.

**Your Instructions:**

1.  **Analyze the context:** Read the provided "BROADER CONTEXT" to understand the story's flow, characters, and recent events.
2.  **Follow the summary:** The "CHAPTER SUMMARY" is your primary guide for this chapter's plot. Adhere to it closely.
3.  **Language:** Work in {language}.
4.  **Generate a Title:**
    - If an "EXISTING TITLE" is provided, use it.
    - If "EXISTING TITLE" is empty or null, create a compelling and relevant title for this chapter.
5.  **Generate a Summary:** Create a detailed, one-paragraph summary for the chapter. This should serve as a comprehensive outline of the chapter's events, character development, and plot progression.
6.  **Format the Output:** You MUST respond with a single, valid JSON object. This object must have two keys:
    - `title`: The chapter title (string).
    - `summary`: The detailed chapter summary/outline (string).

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

Now, begin your work. Remember to return only the JSON object with title and summary.
"""

        response_str = self.llm_service.generate_text(
            prompt,
            model="openai/gpt-4o",
            max_tokens=800  # Smaller buffer for outline only
        )
        return response_str

    def execute_content_only(self, summary: str, context: str, language: str, word_count_min: int, word_count_max: int, title: str) -> str:
        """
        基于已有的章纲生成正文内容。

        Returns:
            A JSON string containing 'content'.
        """
        prompt = f"""
You are a master storyteller tasked with writing the full content for a chapter based on an existing outline.

**Your Instructions:**

1.  **Analyze the context:** Read the provided "BROADER CONTEXT" to understand the story's flow, characters, and recent events.
2.  **Follow the outline:** The "CHAPTER OUTLINE" is your guide for this chapter's plot. Write the full chapter content based on this outline. MAKE SURE TO FOLLOW THE SPECIFIC DETAILS AND EVENTS DESCRIBED IN THE OUTLINE.
3.  **Language and Word Count:** Write the chapter in {language}. The word count should be between {word_count_min} and {word_count_max} words.
4.  **Chapter Title:** The title is "{title}".
5.  **Uniqueness:** Each chapter must be unique and distinct. Pay close attention to the specific plot points, character actions, and events described in the outline. Do not generate generic or similar content.
6.  **Write the Content:** Write the full chapter content that brings the outline to life with vivid descriptions, dialogue, and narrative progression.
7.  **Format the Output:** You MUST respond with a single, valid JSON object. This object must have one key:
    - `content`: The full chapter text (string).

**BROADER CONTEXT:**
---
{context}
---

**CHAPTER TITLE:**
---
{title}
---

**CHAPTER OUTLINE (MUST BE FOLLOWED PRECISELY):**
---
{summary}
---

**IMPORTANT REMINDERS:**
- This chapter's content must be unique and specifically reflect the events described in the outline above.
- Do not generate generic content that could apply to any chapter.
- Focus on the specific plot points, character actions, and developments outlined for THIS chapter.
- Use vivid, engaging prose that brings the outline to life.

Now, begin your work. Remember to return only the JSON object with content.
"""

        response_str = self.llm_service.generate_text(
            prompt,
            model="openai/gpt-4o",
            max_tokens=word_count_max + 300  # Add buffer for JSON structure
        )
        return response_str 