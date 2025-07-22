from .base import BaseAgent
from ...services.llm_service import LLMService
from ...services.agent_data_service import AgentDataService
from ...models.agent_data import AgentType, DataType
import logging

logger = logging.getLogger(__name__)
from ...utils.word_count import count_chinese_words, format_word_count_feedback
from ...utils.json_utils import safe_extract_json_with_fallback
import json
import logging

logger = logging.getLogger(__name__)

class ContentAgent(BaseAgent):
    """
    An agent responsible for generating the main content of a chapter
    based on a summary and broader context.
    """

    def __init__(self, llm_service: LLMService):
        super().__init__(llm_service)

    def execute(self, summary: str, context: str, language: str, word_count_min: int, word_count_max: int, existing_title: str | None, novel_id: int = None, db = None, chapter_number: int = None) -> str:
        """
        Generates the chapter's main content.

        Returns:
            A JSON string containing 'title', 'summary', and 'content'.
        """
        # 尝试最多3次生成符合字数要求的内容
        max_attempts = 3
        for attempt in range(max_attempts):
            prompt = f"""
你是一位顶级的网络小说作家，擅长创作引人入胜、情感丰富的章节内容。你的作品以生动的人物刻画、精彩的对话和强烈的画面感著称，能够让读者完全沉浸在故事世界中。

**严格字数要求:**
章节正文内容必须在{word_count_min}到{word_count_max}字之间。这是强制性要求！
对于中文文本，每个中文字符计为一个字。
如果内容太短，增加更多描写、对话和叙事细节。
如果内容太长，在保持质量的前提下更加简洁。

**故事背景信息:**
---
{context}
---

**现有标题:**
---
{existing_title or "无"}
---

**章节剧情大纲:**
---
{summary}
---

**创作指导原则:**

**1. 开篇吸引力:**
- 用引人注目的场景、对话或内心独白开始
- 立即建立本章的情感基调和紧张感
- 让读者在前几句话就被吸引住

**2. 人物塑造技巧:**
- 通过具体的行动展现人物性格，而不是空洞的描述
- 设计有层次的内心独白，展现人物的复杂心理
- 用个性化的对话方式区分不同角色
- 在关键时刻展现人物的成长和变化

**3. 场景描写要求:**
- 用五感描写创造沉浸式的场景体验
- 环境描写要为情节和情感服务，不要为了描写而描写
- 通过环境细节暗示人物情绪和故事氛围
- 场景转换要自然流畅，有明确的时空逻辑

**4. 对话写作技巧:**
- 每句对话都要推进情节或揭示人物性格
- 用对话的节奏和语气传达情感
- 在对话中加入适当的动作和表情描写
- 避免信息倾倒式的对话，要自然真实

**5. 情感渲染手法:**
- 用具体的生理反应和行为细节表现情感
- 通过环境和氛围烘托人物的内心状态
- 在情感高潮时刻放慢节奏，细致描写
- 用对比和反差增强情感冲击力

**6. 节奏控制策略:**
- 紧张场面用短句和快节奏
- 温馨场面用长句和慢节奏
- 在高潮前适当铺垫和蓄势
- 用悬念和转折保持读者的阅读兴趣

**7. 悬念和钩子设计:**
- 在章节结尾留下强烈的悬念或转折
- 埋下伏笔，为后续情节做铺垫
- 用意外的信息或事件刺激读者继续阅读
- 确保每个章节都有让读者"想知道接下来会怎样"的元素

**8. 语言风格要求:**
- 用生动具体的词汇替代抽象概念
- 多用动词，少用形容词
- 句式要有变化，避免单调重复
- 保持语言的流畅性和可读性

**输出格式要求:**
你必须返回一个有效的JSON对象，包含三个键：
- `title`: 章节标题（字符串）
- `summary`: 章节摘要，一段话概括本章内容（字符串）
- `content`: 完整的章节正文内容（字符串）

**重要提醒:**
- 章节内容必须严格控制在{word_count_min}到{word_count_max}字之间！
- 每一个细节都要为"让读者欲罢不能"这个目标服务
- 要让读者在阅读时产生强烈的画面感和情感共鸣
- 确保内容与前面的故事背景完全一致

现在开始创作这个精彩的章节，记住：你的目标是让读者读完后迫不及待地想看下一章！
"""


            # 检查是否为手动模式，如果是则使用用户指定的模型
            if self.llm_service.settings.mode == 'manual':
                model_id = self.llm_service.current_model
                logger.info(f"Using manual mode model: {model_id}")
                logger.info(f"Manual mode: respecting user's model choice")
            else:
                # 使用模型选择器选择最适合的模型
                model_id, complexity, selection_reason = self.model_selector.select_best_model(
                    prompt=prompt,
                    context=context,
                    task_type=TaskType.CREATIVE_WRITING,
                    expected_output_length=word_count_max,
                    creativity_required=True
                )

                logger.info(f"Selected model {model_id} for chapter content generation (complexity: {complexity.value})")
                logger.info(f"Selection reason: {selection_reason['reason']}")

            response_str = self.llm_service.generate_text(
                prompt,
                model=model_id,
                max_tokens=max(word_count_max * 3, 8000),  # 大幅增加tokens空间，确保内容完整
                max_retries=3
            )

            # 检查LLM是否返回错误
            if response_str.startswith("Error:"):
                logger.error(f"LLM返回错误: {response_str}")
                # 检查是否是致命错误
                if any(error_type in response_str for error_type in ["Invalid API key", "Insufficient API credits", "Access denied"]):
                    raise Exception(f"LLM服务错误: {response_str}")
                # 对于其他错误，使用fallback
                fallback_data = {
                    'content': f"章节内容生成失败，请重试。错误信息：{response_str}"
                }
                return json.dumps(fallback_data, ensure_ascii=False)

            # 准备fallback数据
            fallback_data = {
                'content': f"章节内容生成失败，请重试。（章节标题：{existing_title}）"
            }
            
            # 使用安全的JSON解析
            generated_data = safe_extract_json_with_fallback(response_str, fallback_data)
            content = generated_data.get("content", fallback_data['content'])
            
            # 计算中文字数（更准确的计算方法）
            import re
            # 移除所有空白字符和标点符号，只保留中文字符
            # chinese_chars = re.findall(r'[\u4e00-\u9fff]', content)
            word_count = len(content)
            
            logger.info(f"Generated content word count: {word_count} (target: {word_count_min}-{word_count_max})")
            
            # 检查字数是否在范围内
            if word_count_min <= word_count <= word_count_max:
                logger.info(f"✅ Word count is within range on attempt {attempt + 1}")
                return json.dumps(generated_data, ensure_ascii=False)
            else:
                logger.warning(f"⚠️ Word count {word_count} is outside range {word_count_min}-{word_count_max}, attempt {attempt + 1}")
                
                # 检查是否是截断的响应
                content = generated_data.get("content", "")
                is_truncated = False
                if content:
                    # 检查是否以不完整的句子结尾
                    incomplete_endings = ["，", "。", "！", "？", "；", "：", "…", "——", "—", "-"]
                    is_truncated = any(content.endswith(ending) for ending in incomplete_endings)
                
                if attempt < max_attempts - 1:
                    logger.info("Retrying with adjusted prompt...")
                    # 根据字数调整下一次的提示
                    if word_count < word_count_min or is_truncated:
                        if is_truncated:
                            summary = f"[COMPLETE CONTENT] {summary}. The previous response was truncated. Please ensure the content is complete and reaches at least {word_count_min} words."
                        else:
                            summary = f"[EXPAND CONTENT] {summary}. Make the content longer with more descriptions, dialogue, and details to reach at least {word_count_min} words."
                    else:
                        summary = f"[SHORTEN CONTENT] {summary}. Make the content more concise to stay within {word_count_max} words."

                    continue
                else:
                    logger.warning(f"⚠️ Final attempt failed, returning content with {word_count} words")
                    # 保存数据到数据库
                    if novel_id and db:
                        self._save_content_data(novel_id, db, chapter_number, json.dumps(generated_data, ensure_ascii=False), summary, context)
                    return json.dumps(generated_data, ensure_ascii=False)

        # 保存数据到数据库
        if novel_id and db:
            self._save_content_data(novel_id, db, chapter_number, response_str, summary, context)

        return response_str

    def _save_content_data(self, novel_id: int, db, chapter_number: int, content: str, summary: str, context: str):
        """保存ContentAgent数据到数据库"""
        try:
            agent_data_service = AgentDataService(db)
            data_key = f"chapter_{chapter_number}" if chapter_number else "content"
            agent_data_service.save_agent_data(
                novel_id=novel_id,
                agent_type=AgentType.CONTENT,
                data_type=DataType.CHAPTER_CONTENT,
                data_key=data_key,
                content={
                    "content": content,
                    "summary": summary,
                    "context": context,
                    "chapter_number": chapter_number
                }
            )
            logger.info(f"✅ ContentAgent数据已保存到数据库 (章节{chapter_number})")
        except Exception as e:
            logger.error(f"❌ 保存ContentAgent数据失败: {e}")

    def execute_outline_only(self, summary: str, context: str, language: str, existing_title: str | None) -> str:
        """
        只生成章节大纲（标题和摘要），不生成正文内容。

        Returns:
            A JSON string containing 'title' and 'summary'.
        """
        logger = logging.getLogger(__name__)
        
        prompt = f"""
你是一位经验丰富的网络小说策划师，专门负责创建引人入胜的章节大纲。你的任务是为小说章节创建详细的标题和摘要大纲。

**创作要求:**

1. **深度分析背景:** 仔细阅读提供的"故事背景信息"，理解故事流程、角色关系和最新事件发展。
2. **严格遵循剧情:** "章节剧情指导"是你创作的主要依据，必须严格遵循。
3. **语言要求:** 使用{language}进行创作。
4. **标题生成策略:**
   - 如果提供了"现有标题"，直接使用
   - 如果"现有标题"为空，创建一个引人注目且与内容相关的章节标题
   - 标题要有悬念感，能激发读者的阅读欲望
5. **摘要创作要求:** 创建一个详细的章节摘要大纲，应该包含：
   - 具体的情节发展和关键事件
   - 主要角色的行动和心理变化
   - 重要的对话或冲突场面
   - 情感节奏和氛围营造
   - 与整体故事的连接点
6. **输出格式:** 必须返回一个有效的JSON对象，包含两个键：
   - `title`: 章节标题（字符串）
   - `summary`: 详细的章节摘要大纲（字符串）

**故事背景信息:**
---
{context}
---

**现有标题:**
---
{existing_title or "无"}
---

**章节剧情指导:**
---
{summary}
---

**重要提醒:**
- 摘要要足够详细，让内容生成智能体能据此创作出精彩的章节
- 确保标题和摘要都能吸引读者继续阅读
- 保持与整体故事风格和节奏的一致性

现在开始创作章节大纲，记住只返回JSON对象。
"""


        # 检查是否为手动模式，如果是则使用用户指定的模型
        if self.llm_service.settings.mode == 'manual':
            model_id = self.llm_service.current_model
            logger.info(f"Using manual mode model: {model_id}")
            logger.info(f"Manual mode: respecting user's model choice")
        else:
            # 使用模型选择器选择最适合的模型
            model_id, complexity, selection_reason = self.model_selector.select_best_model(
                prompt=prompt,
                context=context,
                task_type=TaskType.PLOT_DEVELOPMENT,
                expected_output_length=500,
                creativity_required=True
            )

            logger.info(f"Selected model {model_id} for chapter outline generation (complexity: {complexity.value})")
            logger.info(f"Selection reason: {selection_reason['reason']}")

        # 使用重试机制调用LLM
        response_str = self.llm_service.generate_text(
            prompt,
            model=model_id,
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
你是一位顶级的网络小说作家，专门负责基于已有章节大纲创作完整的章节正文内容。你的作品以生动的人物刻画、精彩的对话和强烈的画面感著称。

**严格字数要求:**
章节正文内容必须在{word_count_min}到{word_count_max}字之间。这是强制性要求！
对于中文文本，每个中文字符计为一个字。
如果内容太短，增加更多描写、对话和叙事细节。
如果内容太长，在保持质量的前提下更加简洁。

**创作指导:**

1. **深度理解背景:** 仔细阅读提供的"故事背景信息"，理解故事流程、角色关系和最新事件发展。
2. **严格遵循大纲:** "章节大纲"是你创作的核心指导，必须严格按照大纲中描述的具体细节和事件进行创作。
3. **语言和字数:** 使用{language}创作。字数必须在{word_count_min}到{word_count_max}字之间。这是强制性要求！
4. **章节标题:** 本章标题是"{title}"。
5. **独特性要求:** 每个章节都必须独特且与众不同。仔细关注大纲中描述的具体情节点、角色行动和事件。不要生成通用或相似的内容。
6. **内容创作要求:** 创作完整的章节内容，用生动的描写、对话和叙事推进将大纲变成生动的故事。确保内容在{word_count_min}到{word_count_max}字之间。

**高质量创作技巧:**

**场景塑造:**
- 用五感描写创造沉浸式体验
- 环境细节要为情节和情感服务
- 通过场景暗示人物情绪和故事氛围

**人物刻画:**
- 通过具体行动展现人物性格
- 设计有层次的内心独白
- 用个性化的对话区分不同角色
- 在关键时刻展现人物成长

**对话技巧:**
- 每句对话都要推进情节或揭示性格
- 用对话节奏和语气传达情感
- 加入适当的动作和表情描写
- 避免信息倾倒，保持自然真实

**情感渲染:**
- 用生理反应和行为细节表现情感
- 通过环境烘托人物内心状态
- 在高潮时刻放慢节奏，细致描写
- 用对比和反差增强冲击力

**节奏控制:**
- 紧张场面用短句快节奏
- 温馨场面用长句慢节奏
- 高潮前适当铺垫蓄势
- 用悬念转折保持阅读兴趣

7. **输出格式:** 必须返回一个有效的JSON对象，包含一个键：
   - `content`: 完整的章节正文内容（字符串）

**故事背景信息:**
---
{context}
---

**章节标题:**
---
{title}
---

**章节大纲（必须严格遵循）:**
---
{summary}
---

**重要提醒:**
- 本章内容必须独特，具体反映上述大纲中描述的事件
- 不要生成可以适用于任何章节的通用内容
- 专注于本章大纲中概述的具体情节点、角色行动和发展
- 使用生动引人的文笔将大纲变成生动的故事
- 章节内容必须严格控制在{word_count_min}到{word_count_max}字之间！
- 让读者在阅读时产生强烈的画面感和情感共鸣

现在开始创作，记住只返回包含content的JSON对象。你的目标是让读者读完后迫不及待地想看下一章！
"""


            # 检查是否为手动模式，如果是则使用用户指定的模型
            if self.llm_service.settings.mode == 'manual':
                model_id = self.llm_service.current_model
                logger.info(f"Using manual mode model: {model_id}")
                logger.info(f"Manual mode: respecting user's model choice")
            else:
                # 使用模型选择器选择最适合的模型
                model_id, complexity, selection_reason = self.model_selector.select_best_model(
                    prompt=prompt,
                    context=context,
                    task_type=TaskType.CREATIVE_WRITING,
                    expected_output_length=word_count_max,
                    creativity_required=True
                )

                logger.info(f"Selected model {model_id} for content-only generation (complexity: {complexity.value})")
                logger.info(f"Selection reason: {selection_reason['reason']}")

            response_str = self.llm_service.generate_text(
                prompt,
                model=model_id,
                max_tokens=max(word_count_max * 2, 4000),  # 给更多tokens空间
                max_retries=3
            )

            # 检查LLM是否返回错误
            if response_str.startswith("Error:"):
                logger.error(f"LLM返回错误: {response_str}")
                # 检查是否是致命错误
                if any(error_type in response_str for error_type in ["Invalid API key", "Insufficient API credits", "Access denied"]):
                    raise Exception(f"LLM服务错误: {response_str}")
                # 对于其他错误，使用fallback
                fallback_data = {
                    'content': f"章节内容生成失败，请重试。错误信息：{response_str}"
                }
                return json.dumps(fallback_data, ensure_ascii=False)

            # 准备fallback数据
            fallback_data = {
                'content': f"章节内容生成失败，请重试。（章节标题：{title}）"
            }
            
            # 使用安全的JSON解析
            generated_data = safe_extract_json_with_fallback(response_str, fallback_data)
            content = generated_data.get("content", fallback_data['content'])
            
            # 计算中文字数（去除空格和换行）
            # word_count = len(content.replace(' ', '').replace('\n', '').replace('\r', ''))
            word_count = len(content)
            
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
                        summary = f"[扩展内容] {summary}。请增加更多描写、对话和细节，使内容达到至少{word_count_min}字。"
                    else:
                        summary = f"[精简内容] {summary}。请在保持质量的前提下精简内容，控制在{word_count_max}字以内。"

                    continue
                else:
                    logger.warning(f"⚠️ Final attempt failed, returning content with {word_count} words")
                    return json.dumps(generated_data, ensure_ascii=False)
        
        # 如果所有尝试都失败，返回fallback内容
        fallback_data = {
            'content': f"章节内容生成失败，请重试。（章节标题：{title}）"
        }
        return json.dumps(fallback_data, ensure_ascii=False) 