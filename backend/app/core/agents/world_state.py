import json
import re
from .base import BaseAgent
from ...db.models.novel import Chapter
from ...services.llm_service import LLMService

def _extract_json_from_markdown(text: str) -> str:
    """Finds and extracts a JSON object from a markdown code block."""
    # The pattern looks for a JSON block starting with ```json and ending with ```
    # It's non-greedy and handles various whitespace.
    match = re.search(r"```json\s*(\{.*?\})\s*```", text, re.DOTALL)
    if match:
        return match.group(1)
    # Fallback for cases where there are no markdown backticks
    if text.strip().startswith('{') and text.strip().endswith('}'):
        return text.strip()
    return text # Return original text if no JSON block is found

class WorldStateAgent(BaseAgent):
    """
    Extracts structured information about the world state from a chapter's text.
    """
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service

    def execute(self, chapter: Chapter) -> dict:
        """
        Processes a chapter and extracts world state information.

        Args:
            chapter: The chapter to analyze.

        Returns:
            A dictionary containing the extracted world state facts.
        """
        print(f"Executing WorldStateAgent for chapter: '{chapter.title}'")

        prompt = f"""
You are a data extraction agent for a novelist AI. Your task is to read a chapter of a novel and extract key facts about the story world.
Focus on concrete, objective information. Do not infer or interpret. If no new facts are mentioned, return an empty JSON object.

Output your findings as a JSON object with the following keys (if present in the text):
- "locations": list of new locations mentioned, with a brief description.
- "items": list of new important items, with a brief description.
- "lore": list of new facts, rules, or history about the world.
- "factions": list of new organizations or groups mentioned.

### Chapter Text ###
---
{chapter.content}
---
### End of Chapter Text ###

Now, extract the world state information from the chapter text above and provide it as a single JSON object.

Example Output:
{{
  "locations": [
    {{"name": "Quantum Core", "description": "The central processing unit of the simulation."}}
  ],
  "items": [],
  "lore": [
    "Quantum entanglement can be used for faster-than-light communication."
  ],
  "factions": [
    {{"name": "OmniCorp", "description": "A rival corporation monitoring the protagonist."}}
  ]
}}
"""
        
        response_text = self.llm_service.generate_text(prompt, max_tokens=500)
        
        try:
            # First, extract the clean JSON string from the response
            json_str = _extract_json_from_markdown(response_text)
            extracted_data = json.loads(json_str)
            print("Successfully extracted world state data from chapter.")
            return extracted_data
        except json.JSONDecodeError:
            print(f"Error: WorldStateAgent failed to parse JSON from LLM response: {response_text}")
            return {} 