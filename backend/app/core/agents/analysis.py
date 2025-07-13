from .base import BaseAgent
from ...services.llm_service import LLMService
from ...db.models.novel import Novel as NovelORM
import json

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
You are a professional editor and literary critic. Your task is to analyze the provided novel manuscript and evaluate it on several key dimensions of storytelling.
Provide a thoughtful, constructive, and detailed analysis for each category. Your output must be a valid JSON object.

**Novel Manuscript:**
---
{full_text[:20000]} 
---
**(Note: The manuscript may be truncated for brevity)**

**Analysis Criteria:**
1.  **Plot Coherence (情节连贯性):** Are there plot holes? Do events follow logically?
2.  **Scene Relevance (情景相关性):** Does each scene serve a purpose (advancing plot, developing character, etc.)?
3.  **World Consistency (世界一致性):** Are the rules of the world (magic, technology, etc.) consistently applied?
4.  **Plot Progression (情节推进):** Does the story maintain momentum? Is the pacing effective?
5.  **Character Arc (人物弧光):** Do the main characters undergo meaningful change or development?
6.  **Thematic Development (主旨升华):** Is there a central theme, and is it explored effectively?
7.  **Timeline Consistency (时间线一致性):** Are there any contradictions in the story's timeline?
8.  **Character Voice Consistency (角色声音一致性):** Do characters speak and act in a way that is consistent with their established personalities?

**Instructions:**
Respond with a single JSON object. The keys of the object must be the English names of the criteria (e.g., "plot_coherence"). The values for each key should be a string containing your detailed analysis for that criterion.

Example JSON output format:
{{
  "plot_coherence": "The plot is generally coherent, but there's a minor plot hole in chapter 5 regarding the stolen artifact...",
  "scene_relevance": "Most scenes are relevant, however, the cafe scene in chapter 3 could be cut without affecting the narrative...",
  "world_consistency": "The magic system is applied consistently throughout the novel.",
  ...
}}
"""
        
        print("Generating novel analysis...")
        raw_response = self.llm_service.generate_text(prompt, max_tokens=4000)
        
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