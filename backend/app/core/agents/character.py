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

class CharacterAgent(BaseAgent):
    """
    Extracts and updates structured information about characters from a chapter's text.
    """
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service

    def execute(self, chapter: Chapter, existing_characters: list) -> dict:
        """
        Processes a chapter and extracts updates for character profiles.

        Args:
            chapter: The chapter to analyze.
            existing_characters: A list of known character names to focus on.

        Returns:
            A dictionary where keys are character names and values are their updates.
        """
        print(f"Executing CharacterAgent for chapter: '{chapter.title}'")

        prompt = f"""
You are an expert character analyst for a novelist AI. Your task is to read a chapter of a novel and identify any new information or changes related to the characters.
Focus *only* on the characters listed here: {existing_characters}.
For each character, identify updates in the following categories. If there's no update in a category, omit it.

- "new_goals": New short-term or long-term goals.
- "new_relationships": New or changed relationships with other characters.
- "new_traits": New personality traits, skills, or flaws revealed.
- "key_actions": Significant actions taken by the character in this chapter.

Output your findings as a JSON object where each key is a character's name. The value should be an object containing the updates.
If a character has no updates, do not include them in the JSON. If no characters have updates, return an empty JSON object.

### Chapter Text ###
---
{chapter.content}
---
### End of Chapter Text ###

Now, extract the character updates from the text above for the characters {existing_characters}.

Example Output:
{{
  "Alina": {{
    "new_goals": ["Investigate the quantum anomaly despite the risks."],
    "key_actions": ["Accessed the simulation core directly, bypassing safety protocols."]
  }},
  "Dr. Evans": {{
    "new_relationships": ["Expressed concern for Alina's methods, creating slight tension."]
  }}
}}
"""
        
        response_text = self.llm_service.generate_text(prompt, max_tokens=1000)
        
        try:
            # First, extract the clean JSON string from the response
            json_str = _extract_json_from_markdown(response_text)
            extracted_data = json.loads(json_str)
            print("Successfully extracted character data from chapter.")
            return extracted_data
        except json.JSONDecodeError:
            print(f"Error: CharacterAgent failed to parse JSON from LLM response: {response_text}")
            return {} 