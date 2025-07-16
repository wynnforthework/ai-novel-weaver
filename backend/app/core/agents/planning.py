import json
from .base import BaseAgent
from ...services.llm_service import LLMService
from ...db.models.novel import Novel

class PlanningEvaluationAgent(BaseAgent):
    """
    Decides the next action in the creative pipeline: generate a new volume,
    a new arc, or a new chapter.
    """
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service

    def execute(self, novel: Novel) -> str:
        """
        Evaluates the novel's state and decides the next step.

        Returns:
            A string decision: "GENERATE_NEW_VOLUME", "GENERATE_NEW_ARC", or "GENERATE_CHAPTER".
        """
        print("Executing PlanningEvaluationAgent...")
        
        # Create a simplified summary of the novel's structure for the prompt
        novel_summary = self._summarize_novel(novel)

        prompt = f"""
你是一位资深的小说结构规划师，负责决定小说创作的下一步行动。你需要分析小说的当前状态，并根据叙事节奏和结构规律做出最合理的决策。

**小说当前状态：**
```json
{json.dumps(novel_summary, indent=2)}
```

**结构分析要点：**

1. **整体架构评估：**
   - 当前小说的整体结构是否平衡
   - 各卷之间的主题和情感弧线是否形成有效对比
   - 故事是否在朝着最终目标稳步推进

2. **卷级规划考量：**
   - 标准卷应包含2-4个情节弧线
   - 每个卷应有明确的主题和核心冲突
   - 当前卷的主要目标是否已经完成
   - 是否需要新卷来引入全新的故事阶段或主题

3. **情节弧线评估：**
   - 标准情节弧线应包含5-10个章节
   - 当前情节弧线是否已经完成其核心目标
   - 当前情节弧线是否已经过长（超过10章）
   - 是否需要新的情节弧线来引入新的冲突或转折

4. **章节连贯性：**
   - 当前情节弧线是否需要更多章节来完成
   - 下一章节是否有明确的叙事目的
   - 读者期待是否需要通过新章节来满足

**决策规则：**
- 如果当前卷的主要目标已完成，或需要引入全新主题，应开始新卷
- 如果当前情节弧线的目标已完成（或变得过长），应开始新的情节弧线
- 否则，应继续为当前情节弧线创作下一章节

**你的决策：**
根据以上分析，请做出单一明确的决策，你的回答必须且只能是以下选项之一：
- GENERATE_NEW_VOLUME（生成新卷）
- GENERATE_NEW_ARC（生成新情节弧线）
- GENERATE_CHAPTER（生成新章节）
"""
        
        # For now, we'll use a simple logic instead of an LLM call to make this deterministic.
        # This can be swapped with a real LLM call when more complex logic is needed.
        
        decision = self._get_decision_based_on_rules(novel)

        # In a full implementation, you would use:
        # response = self.llm_service.generate_text(prompt, max_tokens=10)
        # decision = self._parse_llm_response(response)

        print(f"Planning decision: {decision}")
        return decision

    def _summarize_novel(self, novel: Novel) -> dict:
        """Creates a JSON-serializable summary of the novel's structure."""
        current_volume = novel.volumes[-1] if novel.volumes else None
        current_arc = current_volume.arcs[-1] if current_volume and current_volume.arcs else None

        return {
            "title": novel.title,
            "total_volumes": len(novel.volumes),
            "current_volume": {
                "number": len(novel.volumes),
                "total_arcs": len(current_volume.arcs) if current_volume else 0,
            } if current_volume else "N/A",
            "current_arc": {
                "number": len(current_volume.arcs) if current_volume else 0,
                "total_chapters": len(current_arc.chapters) if current_arc else 0,
            } if current_arc else "N/A",
        }
    
    def _get_decision_based_on_rules(self, novel: Novel) -> str:
        """A simple, rule-based decision maker to avoid LLM costs during testing."""
        if not novel.volumes:
            print("Rule: Novel is empty. Generating first Volume.")
            return "GENERATE_NEW_VOLUME"

        current_volume = novel.volumes[-1]
        if not current_volume.arcs:
            print("Rule: Current volume has no arcs. Generating first Arc.")
            return "GENERATE_NEW_ARC"

        current_arc = current_volume.arcs[-1]
        # Rule: Start new arc after 3 chapters for testing purposes
        if len(current_arc.chapters) >= 3:
            # Rule: Start new volume after 2 arcs
            if len(current_volume.arcs) >= 2:
                print("Rule: Volume is complete. Generating new Volume.")
                return "GENERATE_NEW_VOLUME"
            else:
                print("Rule: Arc is complete. Generating new Arc.")
                return "GENERATE_NEW_ARC"
        
        print("Rule: Current arc is not finished. Generating new Chapter.")
        return "GENERATE_CHAPTER"

    def _parse_llm_response(self, response: str) -> str:
        """Safely parses the LLM's decision."""
        if "GENERATE_NEW_VOLUME" in response:
            return "GENERATE_NEW_VOLUME"
        if "GENERATE_NEW_ARC" in response:
            return "GENERATE_NEW_ARC"
        return "GENERATE_CHAPTER" 