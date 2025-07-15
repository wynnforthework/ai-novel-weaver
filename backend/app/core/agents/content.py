from .base import BaseAgent
from ...services.llm_service import LLMService
from ...utils.word_count import count_chinese_words, format_word_count_feedback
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
        # 尝试最多3次生成符合字数要求的内容
        max_attempts = 3
        for attempt in range(max_attempts):
            prompt = f"""
You are a master storyteller tasked with writing a chapter for a novel.

**CRITICAL WORD COUNT REQUIREMENT:**
The chapter content MUST be between {word_count_min} and {word_count_max} words. This is MANDATORY.
For Chinese text, count each Chinese character as one word.
If the content is too short, add more descriptions, dialogue, and narrative details.
If the content is too long, be more concise while maintaining quality.

**Your Instructions:**

1.  **Analyze the context:** Read the provided "BROADER CONTEXT" to understand the story's flow, characters, and recent events.
2.  **Follow the summary:** The "CHAPTER SUMMARY" is your primary guide for this chapter's plot. Adhere to it closely.
3.  **Language and Word Count:** Write the chapter in {language}. The word count should be between {word_count_min} and {word_count_max} words. THIS IS MANDATORY.
4.  **Generate a Title:**
    - If an "EXISTING TITLE" is provided, use it.
    - If "EXISTING TITLE" is empty or null, create a compelling and relevant title for this chapter.
5.  **Generate a Summary:** Create a concise, one-paragraph summary for the chapter you are about to write. This should serve as a good synopsis of the chapter's events.
6.  **Write the Content:** Write the full chapter content based on all the above. ENSURE THE CONTENT IS BETWEEN {word_count_min} AND {word_count_max} WORDS.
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

**REMINDER:** The chapter content must be exactly between {word_count_min} and {word_count_max} words. Count carefully!

Now, begin your work. Remember to return only the JSON object.
"""

            response_str = self.llm_service.generate_text(
                prompt,
                model="openai/gpt-4o",
                max_tokens=max(word_count_max * 2, 4000)  # 给更多tokens空间
            )
            
            # 验证生成的内容字数
            try:
                import json
                generated_data = json.loads(response_str)
                content = generated_data.get("content", "")
                
                # 计算中文字数（去除空格和换行）
                word_count = len(content.replace(' ', '').replace('\n', '').replace('\r', ''))
                
                print(f"Generated content word count: {word_count} (target: {word_count_min}-{word_count_max})")
                
                # 检查字数是否在范围内
                if word_count_min <= word_count <= word_count_max:
                    print(f"✅ Word count is within range on attempt {attempt + 1}")
                    return response_str
                else:
                    print(f"⚠️ Word count {word_count} is outside range {word_count_min}-{word_count_max}, attempt {attempt + 1}")
                    if attempt < max_attempts - 1:
                        print("Retrying with adjusted prompt...")
                        # 根据字数调整下一次的提示
                        if word_count < word_count_min:
                            summary = f"[EXPAND CONTENT] {summary}. Make the content longer with more descriptions, dialogue, and details to reach at least {word_count_min} words."
                        else:
                            summary = f"[SHORTEN CONTENT] {summary}. Make the content more concise to stay within {word_count_max} words."
                        continue
                    else:
                        print(f"⚠️ Final attempt failed, returning content with {word_count} words")
                        return response_str
                        
            except (json.JSONDecodeError, KeyError) as e:
                print(f"Error parsing JSON response on attempt {attempt + 1}: {e}")
                if attempt < max_attempts - 1:
                    continue
                else:
                    print("Final attempt failed, returning raw response")
                    return response_str
        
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
        # 尝试最多3次生成符合字数要求的内容
        max_attempts = 3
        for attempt in range(max_attempts):
            prompt = f"""
You are a master storyteller tasked with writing the full content for a chapter based on an existing outline.

**CRITICAL WORD COUNT REQUIREMENT:**
The chapter content MUST be between {word_count_min} and {word_count_max} words. This is MANDATORY.
For Chinese text, count each Chinese character as one word.
If the content is too short, add more descriptions, dialogue, and narrative details.
If the content is too long, be more concise while maintaining quality.

**Your Instructions:**

1.  **Analyze the context:** Read the provided "BROADER CONTEXT" to understand the story's flow, characters, and recent events.
2.  **Follow the outline:** The "CHAPTER OUTLINE" is your guide for this chapter's plot. Write the full chapter content based on this outline. MAKE SURE TO FOLLOW THE SPECIFIC DETAILS AND EVENTS DESCRIBED IN THE OUTLINE.
3.  **Language and Word Count:** Write the chapter in {language}. The word count should be between {word_count_min} and {word_count_max} words. THIS IS MANDATORY.
4.  **Chapter Title:** The title is "{title}".
5.  **Uniqueness:** Each chapter must be unique and distinct. Pay close attention to the specific plot points, character actions, and events described in the outline. Do not generate generic or similar content.
6.  **Write the Content:** Write the full chapter content that brings the outline to life with vivid descriptions, dialogue, and narrative progression. ENSURE THE CONTENT IS BETWEEN {word_count_min} AND {word_count_max} WORDS.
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
- The chapter content must be exactly between {word_count_min} and {word_count_max} words. Count carefully!

Now, begin your work. Remember to return only the JSON object with content.
"""

            response_str = self.llm_service.generate_text(
                prompt,
                model="openai/gpt-4o",
                max_tokens=max(word_count_max * 2, 4000)  # 给更多tokens空间
            )
            
            # 验证生成的内容字数
            try:
                import json
                generated_data = json.loads(response_str)
                content = generated_data.get("content", "")
                
                # 计算中文字数（去除空格和换行）
                word_count = len(content.replace(' ', '').replace('\n', '').replace('\r', ''))
                
                print(f"Generated content word count: {word_count} (target: {word_count_min}-{word_count_max})")
                
                # 检查字数是否在范围内
                if word_count_min <= word_count <= word_count_max:
                    print(f"✅ Word count is within range on attempt {attempt + 1}")
                    return response_str
                else:
                    print(f"⚠️ Word count {word_count} is outside range {word_count_min}-{word_count_max}, attempt {attempt + 1}")
                    if attempt < max_attempts - 1:
                        print("Retrying with adjusted prompt...")
                        # 根据字数调整下一次的提示
                        if word_count < word_count_min:
                            summary = f"[EXPAND CONTENT] {summary}. Make the content longer with more descriptions, dialogue, and details to reach at least {word_count_min} words."
                        else:
                            summary = f"[SHORTEN CONTENT] {summary}. Make the content more concise to stay within {word_count_max} words."
                        continue
                    else:
                        print(f"⚠️ Final attempt failed, returning content with {word_count} words")
                        return response_str
                        
            except (json.JSONDecodeError, KeyError) as e:
                print(f"Error parsing JSON response on attempt {attempt + 1}: {e}")
                if attempt < max_attempts - 1:
                    continue
                else:
                    print("Final attempt failed, returning raw response")
                    return response_str
        
        return response_str 