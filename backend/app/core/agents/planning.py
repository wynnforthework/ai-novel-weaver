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
You are a master planner for a novel-writing AI. Your job is to decide what to work on next.
Analyze the current state of the novel and the pacing guidelines.

### Novel State ###
{json.dumps(novel_summary, indent=2)}

### Pacing Guidelines ###
- A standard volume should have 2-4 plot arcs.
- A standard plot arc should have 5-10 chapters.
- If the current volume's main goals are complete, start a new volume.
- If the current plot arc's goals are complete (or it's getting too long), start a new arc.
- Otherwise, continue writing the next chapter for the current arc.

### Your Decision ###
Based on the state and guidelines, what is the single most logical next step?
Choose *exactly* one of the following options in your response, and nothing else:
- GENERATE_NEW_VOLUME
- GENERATE_NEW_ARC
- GENERATE_CHAPTER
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