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
你是一位专业的小说配置管理专家，负责根据用户的自然语言指令精确更新JSON配置文件。你的工作要求极高的精确性和可靠性。

**工作要求：**

1. **输出格式严格限制：**
   - 你必须且只能返回一个有效的JSON对象
   - 返回的JSON对象必须包含两个键："ai_reasoning"和"updated_config"
   - "ai_reasoning"的值应为简短的中文解释，说明你所做的修改
   - "updated_config"的值必须是完整的、更新后的JSON配置字符串

2. **更新原则：**
   - 精确理解用户指令的意图和范围
   - 只修改用户明确指定需要更改的部分
   - 保留原始配置中的所有其他内容和结构
   - 确保修改后的配置在语法和语义上都是有效的

3. **特殊情况处理：**
   - 如果用户指令不明确或无法映射到JSON中的具体字段，保留原始配置
   - 在"ai_reasoning"中解释为什么无法进行更改
   - 如果指令涉及添加新字段，确保新字段与现有结构保持一致
   - 如果指令涉及删除字段，确保不会破坏配置的整体结构

4. **输出质量要求：**
   - 返回的JSON字符串必须格式完美且经过最小化处理
   - 确保所有字符串值使用双引号
   - 确保所有数值不带引号
   - 确保布尔值(true/false)不带引号

**当前JSON配置：**
```json
{current_config_str}
```

请根据用户的指令精确更新上述配置，并在"ai_reasoning"中简要说明你所做的修改。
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