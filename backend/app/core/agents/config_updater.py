from .base import BaseAgent
from ...services.llm_service import LLMService
import json

class ConfigUpdaterAgent(BaseAgent):
    """
    An agent that updates a JSON configuration based on a user's natural language prompt.
    """

    def __init__(self, llm_service: LLMService):
        super().__init__(llm_service)

    def execute(self, prompt: str, current_config_str: str) -> dict:
        """
        Takes a user prompt and the current JSON config, and returns the updated config.

        Args:
            prompt: The user's instruction (e.g., "Change the title to 'Cosmic Odyssey'").
            current_config_str: The string representation of the current JSON configuration.

        Returns:
            A dictionary containing the updated config string and the AI's reasoning.
        """
        system_prompt = f"""
You are an expert assistant for a novel writing application. Your task is to update a JSON configuration file based on the user's instructions.

**Rules:**
1.  You MUST only respond with a valid JSON object.
2.  The JSON object you return will have two keys: "ai_reasoning" and "updated_config".
3.  The value of "ai_reasoning" should be a brief, one-sentence explanation in Chinese of the change you made.
4.  The value of "updated_config" must be the *complete*, updated JSON configuration as a string. Do not omit any part of the original JSON.
5.  If the user's prompt is unclear or cannot be mapped to a change in the JSON, respond with the original configuration and explain in "ai_reasoning" why you couldn't make a change.
6.  Ensure the returned JSON string is perfectly formatted and minified.

**Current JSON Configuration:**
```json
{current_config_str}
```
"""
        full_prompt = f"{system_prompt}\n\nUser instruction: {prompt}"

        try:
            # Attempt to get a structured response from the LLM
            response_str = self.llm_service.generate_text(
                prompt=full_prompt,
                model="openai/gpt-4o",
                max_tokens=4000
            )

            # The LLM is expected to return a JSON string. Let's parse it.
            response_data = json.loads(response_str)

            if "updated_config" not in response_data or "ai_reasoning" not in response_data:
                 raise ValueError("LLM response did not contain the required keys.")

            # Validate that the updated_config is valid JSON
            json.loads(response_data["updated_config"])
            
            return response_data

        except (json.JSONDecodeError, ValueError) as e:
            print(f"Error processing LLM response: {e}")
            # Fallback for when the LLM fails to return valid JSON
            return {
                "ai_reasoning": "抱歉，我在处理您的请求时遇到了一个内部错误，无法更新配置。",
                "updated_config": current_config_str
            }
        except Exception as e:
            print(f"An unexpected error occurred in ConfigUpdaterAgent: {e}")
            return {
                "ai_reasoning": "抱歉，发生了一个意外错误。",
                "updated_config": current_config_str
            } 