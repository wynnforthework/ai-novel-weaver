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
你是一位资深的小说编辑，专门负责根据反馈意见修改和提升章节质量。你的任务是重写一个章节，解决评审者指出的问题，同时保持故事的连贯性和吸引力。

**严格字数要求:**
{word_count_instruction}
对于中文文本，每个中文字符计为一个字。
如果内容太短，增加更多描写、对话和叙事细节。
如果内容太长，在保持质量的前提下更加简洁。

**修改指导原则:**

1. **忠于原始大纲:** 修改后的章节必须严格遵循原始章节摘要的情节走向和关键点。
2. **全面解决反馈:** 必须针对性地解决所有列出的问题点，不能遗漏任何反馈。
3. **保持风格一致:** 修改后的内容应与整体小说风格保持一致，语言为: {language}。
4. **严控字数:** 修改后的内容必须严格控制在{word_count_min}到{word_count_max}字之间。

**修改技巧指南:**

1. **情节修复:**
   - 解决逻辑漏洞时，确保新的解释自然融入故事
   - 修复不连贯的情节时，添加必要的过渡和铺垫
   - 解决角色行为不一致问题时，提供合理的动机解释

2. **人物塑造增强:**
   - 加深角色动机和心理描写
   - 通过具体细节展现角色性格
   - 确保对话风格符合角色特点

3. **场景优化:**
   - 增强场景的沉浸感和画面感
   - 平衡描写与情节推进的比例
   - 确保场景转换流畅自然

4. **节奏调整:**
   - 紧张场面使用短句和快节奏
   - 情感场面使用长句和细节描写
   - 确保高潮前有足够的铺垫

5. **语言提升:**
   - 消除重复和冗余表达
   - 用生动具体的词汇替换抽象词汇
   - 确保对话自然且有个性

### 原始章节摘要（必须遵循） ###
---
{summary}
---

### 原始章节内容（需要修改） ###
---
{original_content}
---

### 需要解决的问题（必须全部处理） ###
---
{feedback_str}
---

**重要提醒:** 修改后的章节内容必须严格控制在{word_count_min}到{word_count_max}字之间！

### 修改后的章节内容 ({language}) ###
现在，请提供完整的修改版章节内容，确保解决所有指出的问题，同时保持故事的吸引力和连贯性。
"""

            improved_content = self.llm_service.generate_text(
                prompt, 
                max_tokens=max(word_count_max * 2, 4000)
            )
            
            # 验证生成的内容字数
            # word_count = len(improved_content.replace(' ', '').replace('\n', '').replace('\r', ''))
            word_count = len(improved_content)
            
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