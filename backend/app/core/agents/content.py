from .base import BaseAgent
from ...services.llm_service import LLMService
from ...utils.word_count import count_chinese_words, format_word_count_feedback
from ...utils.json_utils import safe_extract_json_with_fallback
import json
import logging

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
                max_tokens=max(word_count_max * 2, 4000),  # 给更多tokens空间
                max_retries=3
            )
            
            # 准备fallback数据
            fallback_data = {
                'content': f"章节内容生成失败，请重试。（章节标题：{title}）"
            }
            
            # 使用安全的JSON解析
            generated_data = safe_extract_json_with_fallback(response_str, fallback_data)
            content = generated_data.get("content", fallback_data['content'])
            
            # 计算中文字数（去除空格和换行）
            word_count = len(content.replace(' ', '').replace('\n', '').replace('\r', ''))
            
            logger.info(f"Generated content word count: {word_count} (target: {word_count_min}-{word_count_max})")
            
            # 检查字数是否在范围内
            if word_count_min <= word_count <= word_count_max:
                logger.info(f"✅ Word count is within range on attempt {attempt + 1}")
                return json.dumps(generated_data, ensure_ascii=False)
            else:
                logger.warning(f"⚠️ Word count {word_count} is outside range {word_count_min}-{word_count_max}, attempt {attempt + 1}")
                if attempt < max_attempts - 1:
                    logger.info("Retrying with adjusted prompt...")
                    # 根据字数调整下一次的提示
                    if word_count < word_count_min:
                        summary = f"[EXPAND CONTENT] {summary}. Make the content longer with more descriptions, dialogue, and details to reach at least {word_count_min} words."
                    else:
                        summary = f"[SHORTEN CONTENT] {summary}. Make the content more concise to stay within {word_count_max} words."
                    continue
                else:
                    logger.warning(f"⚠️ Final attempt failed, returning content with {word_count} words")
                    return json.dumps(generated_data, ensure_ascii=False)
        
        return response_str

    def execute_outline_only(self, summary: str, context: str, language: str, existing_title: str | None) -> str:
        """
        只生成章节大纲（标题和摘要），不生成正文内容。

        Returns:
            A JSON string containing 'title' and 'summary'.
        """
        logger = logging.getLogger(__name__)
        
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

        # 使用重试机制调用LLM
        response_str = self.llm_service.generate_text(
            prompt,
            model="openai/gpt-4o",
            max_tokens=800,  # Smaller buffer for outline only
            max_retries=3
        )
        
        # 准备fallback数据
        fallback_data = {
            'title': existing_title or "章节标题",
            'summary': summary or "章节摘要"
        }
        
        # 使用安全的JSON解析
        generated_data = safe_extract_json_with_fallback(response_str, fallback_data)
        
        # 返回JSON字符串
        return json.dumps(generated_data, ensure_ascii=False)

    def execute_content_only(self, summary: str, context: str, language: str, word_count_min: int, word_count_max: int, title: str) -> str:
        """
        基于已有的章纲生成正文内容。

        Returns:
            A JSON string containing 'content'.
        """
        logger = logging.getLogger(__name__)
        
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
                max_tokens=max(word_count_max * 2, 4000),  # 给更多tokens空间
                max_retries=3
            )
            
            # 准备fallback数据
            fallback_data = {
                'content': f"章节内容生成失败，请重试。（章节标题：{title}）"
            }
            
            # 使用安全的JSON解析
            generated_data = safe_extract_json_with_fallback(response_str, fallback_data)
            content = generated_data.get("content", fallback_data['content'])
            
            # 计算中文字数（去除空格和换行）
            word_count = len(content.replace(' ', '').replace('\n', '').replace('\r', ''))
            
            logger.info(f"Generated content word count: {word_count} (target: {word_count_min}-{word_count_max})")
            
            # 检查字数是否在范围内
            if word_count_min <= word_count <= word_count_max:
                logger.info(f"✅ Word count is within range on attempt {attempt + 1}")
                return json.dumps(generated_data, ensure_ascii=False)
            else:
                logger.warning(f"⚠️ Word count {word_count} is outside range {word_count_min}-{word_count_max}, attempt {attempt + 1}")
                if attempt < max_attempts - 1:
                    logger.info("Retrying with adjusted prompt...")
                    # 根据字数调整下一次的提示
                    if word_count < word_count_min:
                        summary = f"[EXPAND CONTENT] {summary}. Make the content longer with more descriptions, dialogue, and details to reach at least {word_count_min} words."
                    else:
                        summary = f"[SHORTEN CONTENT] {summary}. Make the content more concise to stay within {word_count_max} words."
                    continue
                else:
                    logger.warning(f"⚠️ Final attempt failed, returning content with {word_count} words")
                    return json.dumps(generated_data, ensure_ascii=False)
        
        # 如果所有尝试都失败，返回fallback内容
        fallback_data = {
            'content': f"章节内容生成失败，请重试。（章节标题：{title}）"
        }
        return json.dumps(fallback_data, ensure_ascii=False) 