from .base import BaseAgent
from ...services.llm_service import LLMService, TaskType
from ...db.models.novel import Novel as NovelORM
import json
import logging

logger = logging.getLogger(__name__)

class NovelAnalysisAgent(BaseAgent):
    """
    An agent that analyzes an entire novel for narrative consistency and quality.
    """
    def __init__(self, llm_service: LLMService):
        super().__init__(llm_service)

    def execute(self, novel: NovelORM) -> dict:
        """
        Analyzes the novel based on a set of predefined criteria.

        Args:
            novel: The full Novel ORM object with all its content.

        Returns:
            A dictionary containing the analysis results.
        """
        print(f"Executing NovelAnalysisAgent for novel: '{novel.title}'")

        # Consolidate all chapter content into a single string for analysis
        full_text = "\n\n---\n\n".join(
            f"### {chapter.title}\n\n{chapter.content}"
            for volume in novel.volumes
            for arc in volume.arcs
            for chapter in arc.chapters
        )

        if not full_text:
            return {"error": "The novel has no content to analyze."}

        prompt = f"""
你是一位资深的文学编辑和小说评论家，擅长分析长篇小说的结构、情节和人物发展。你的任务是对提供的小说进行全面、专业的分析评估，并提出具体、可行的改进建议。

**分析要求：**
1. 提供深入、细致的分析，不要流于表面
2. 指出具体的问题和亮点，并引用具体章节或情节作为例证
3. 分析要客观公正，既要肯定成功之处，也要指出需要改进的地方
4. 所有建议都应具体、可行，能够直接指导作者进行修改
5. 输出必须是有效的JSON对象，格式见下文

**小说内容：**
---
{full_text[:20000]} 
---
**（注：内容可能因篇幅限制而被截断）**

**分析维度：**

1. **情节连贯性(plot_coherence)：**
   - 情节是否存在逻辑漏洞或矛盾？
   - 事件发展是否合理自然？
   - 因果关系是否清晰？
   - 情节转折是否有足够的铺垫？

2. **场景相关性(scene_relevance)：**
   - 每个场景是否都服务于情节推进或人物发展？
   - 是否存在可以删减的冗余场景？
   - 关键场景是否得到了充分展开？
   - 场景之间的过渡是否自然流畅？

3. **世界设定一致性(world_consistency)：**
   - 世界规则(魔法系统、科技水平等)是否始终如一？
   - 设定的内部逻辑是否自洽？
   - 世界背景是否足够丰富且有说服力？
   - 设定是否服务于故事主题？

4. **情节节奏(plot_progression)：**
   - 故事是否保持适当的前进动力？
   - 节奏控制是否有效，紧张与舒缓是否平衡？
   - 高潮部分是否有足够的铺垫和冲击力？
   - 是否存在节奏拖沓或过于仓促的部分？

5. **人物成长(character_arc)：**
   - 主要角色是否经历了有意义的变化或成长？
   - 人物的变化是否有合理的动机和过程？
   - 配角是否得到了适当的发展？
   - 人物成长是否与故事主题相呼应？

6. **主题深度(thematic_depth)：**
   - 小说是否有明确的中心主题？
   - 主题是否通过情节和人物得到了有效探索？
   - 主题表达是否深刻且有思想价值？
   - 主题与读者的情感共鸣点是否建立？

7. **时间线一致性(timeline_consistency)：**
   - 故事时间线是否存在矛盾？
   - 事件顺序是否合理？
   - 时间跨度的处理是否恰当？
   - 回忆和闪回的使用是否有效？

8. **角色声音一致性(character_voice_consistency)：**
   - 角色的言行是否符合其已建立的性格特点？
   - 对话风格是否能区分不同角色？
   - 角色反应是否符合其动机和背景？
   - 角色成长是否自然，避免了突兀的性格变化？

9. **情感共鸣(emotional_resonance)：**
   - 故事是否能引起读者的情感投入？
   - 关键情感场景是否有力量和说服力？
   - 角色的情感变化是否能引起读者共鸣？
   - 情感铺垫是否充分，避免了情感过度或不足？

10. **读者吸引力(reader_engagement)：**
    - 故事是否有足够的悬念和吸引力？
    - 是否有让读者想继续阅读的钩子？
    - 情节是否避免了可预测性和套路化？
    - 故事是否提供了足够的满足感和阅读价值？

**输出格式要求：**
请以单一JSON对象的形式回应。对象的键必须是分析维度的英文名称(如"plot_coherence")，值应该是包含该维度详细分析的字符串。每个分析应包含具体问题、成功之处和改进建议。

输出示例格式：
{{
  "plot_coherence": "情节整体连贯，但第5章关于被盗神器的情节存在逻辑漏洞。主角发现神器被盗后的反应过于平淡，与其之前对神器的重视程度不符。建议增加主角的紧迫感和寻找行动，或解释其平静反应的原因。优点是第8章神器真相的揭示巧妙地解释了前面的疑点，展现了精心的布局。",
  "scene_relevance": "大部分场景都服务于情节推进，但第3章咖啡馆的场景可以删减，因为它既不推动情节也不发展人物。建议将该场景中少量有用的信息整合到其他场景中。值得称赞的是第7章的战斗场景不仅推动了情节，还展现了主角的成长和价值观冲突。",
  ...
}}
"""
        
        # 使用模型选择器选择最适合的模型
        model_id, complexity, selection_reason = self.model_selector.select_best_model(
            prompt=prompt,
            context=full_text[:5000],  # 使用部分小说内容作为上下文
            task_type=TaskType.ANALYSIS,
            expected_output_length=4000,
            creativity_required=False  # 分析任务不需要高创意性
        )
        
        logger.info(f"Selected model {model_id} for novel analysis (complexity: {complexity.value})")
        logger.info(f"Selection reason: {selection_reason['reason']}")
        
        print("Generating novel analysis...")
        raw_response = self.llm_service.generate_text(
            prompt, 
            model=model_id,
            max_tokens=4000
        )
        
        try:
            # Clean up the response to ensure it's valid JSON
            json_response = raw_response.strip()
            if json_response.startswith("```json"):
                json_response = json_response[7:]
            if json_response.endswith("```"):
                json_response = json_response[:-3]
            
            analysis_result = json.loads(json_response)
            print("Successfully generated and parsed novel analysis.")
            return analysis_result
        except json.JSONDecodeError as e:
            print(f"Failed to parse LLM response as JSON: {e}")
            print(f"Raw response was: {raw_response}")
            return {"error": "Failed to generate a valid analysis. The AI's response was not in the correct format."} 