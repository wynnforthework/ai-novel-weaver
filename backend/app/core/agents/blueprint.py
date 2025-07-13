from .base import BaseAgent
from ...services.llm_service import LLMService
from typing import Optional

class StoryBlueprintAgent(BaseAgent):
    """
    An agent that takes a high-level concept and generates a structured, multi-volume story blueprint for a web novel.
    """
    def __init__(self, llm_service: LLMService):
        super().__init__(llm_service)

    def execute(self, concept: str, pacing_metadata: Optional[dict] = None) -> str:
        """
        Generates the story blueprint.

        Args:
            concept: The high-level idea for the novel.
            pacing_metadata: Optional data about pacing, e.g., target word count.

        Returns:
            A string containing the structured story blueprint.
        """
        prompt = f"""
You are a master storyteller and world-builder specializing in epic web novels.
Your task is to take a simple concept and expand it into a grand, multi-volume story blueprint.
The blueprint should be structured, detailed, and provide a clear narrative roadmap.

**Core Concept:**
{concept}

**Instructions:**
1.  **Structure:** Divide the story into at least three distinct volumes.
2.  **Volume Content:** For each volume, provide a title and a detailed summary of its main plot, key events, and character development.
3.  **Arcs:** Within each volume, outline 2-3 major plot arcs. For each arc, describe its central conflict, rising action, climax, and resolution.
4.  **World-Building:** Weave in key world-building elements naturally within the outlines.
5.  **Ending:** Provide a satisfying and conclusive ending for the entire story in the final volume.
6.  **Format:** Use clear headings for volumes and arcs.

Generate the story blueprint now.
"""
        
        print("Generating story blueprint from concept...")
        blueprint = self.llm_service.generate_text(prompt, max_tokens=4000)
        print("Successfully generated story blueprint.")
        return blueprint 