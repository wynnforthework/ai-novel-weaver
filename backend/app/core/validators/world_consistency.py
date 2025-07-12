import json
from typing import Dict, Any
from .base import BaseValidator, ValidationResult
from app.services.llm_service import LLMService
from ...db.models.novel import Chapter

class WorldConsistencyValidator(BaseValidator):
    """
    Validates if a chapter is consistent with the established world state.
    """
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service

    def execute(self, chapter: Chapter, world_state: dict) -> ValidationResult:
        """
        Checks for contradictions between the chapter text and the world state.
        """
        print(f"Executing WorldConsistencyValidator for chapter: '{chapter.title}'")

        if not world_state or not any(world_state.values()):
            return ValidationResult(passed=True, reason="World state is empty, nothing to check against.")

        world_state_str = json.dumps(world_state, indent=2)

        prompt = f"""
You are a meticulous fact-checker for a novelist AI. Your task is to determine if the given Chapter Text contradicts the established World State Facts.
The World State contains the ground truth of the story world. The Chapter Text must not violate these facts.

### World State Facts (Ground Truth) ###
---
{world_state_str}
---
### End of World State Facts ###


### Chapter Text to Verify ###
---
{chapter.content}
---
### End of Chapter Text ###


### Your Analysis ###
Does the Chapter Text contain any direct contradictions to the World State Facts?
Your answer must be a single word: YES or NO.

If the answer is YES, on the next line, provide a brief, one-sentence explanation of the *main* contradiction you found.

Example 1:
NO

Example 2:
YES
The chapter mentions a 'blue sky', but the world state explicitly says the sky is 'crimson'.
"""
        response_text = self.llm_service.generate_text(prompt, max_tokens=100)
        
        lines = response_text.strip().split('\n')
        decision = lines[0].upper()

        if "NO" in decision:
            print("WorldConsistencyValidator: Passed.")
            return ValidationResult(passed=True, reason="No contradictions found with the world state.")
        else:
            reason = lines[1] if len(lines) > 1 else "Contradiction found, but no specific reason provided by LLM."
            print(f"WorldConsistencyValidator: Failed. Reason: {reason}")
            return ValidationResult(passed=False, reason=reason) 