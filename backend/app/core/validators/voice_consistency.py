from typing import Dict, Any
from .base import BaseValidator, ValidationResult
from ...services.llm_service import LLMService


class VoiceConsistencyValidator(BaseValidator):
    """
    角色声音一致性验证器，检查角色对话和行为是否符合其设定
    """
    
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service
        self.name = "VoiceConsistencyValidator"
    
    def execute(self, content: Any) -> ValidationResult:
        """执行验证检查（同步版本）"""
        import asyncio
        try:
            # 使用事件循环运行异步方法
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # 如果已经在事件循环中，创建一个新的事件循环
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(asyncio.run, self._validate_async(content))
                    return future.result()
            else:
                return loop.run_until_complete(self._validate_async(content))
        except Exception as e:
            return ValidationResult(
                passed=False,
                score=0.0,
                feedback=f"验证过程出错: {str(e)}",
                details={"error": str(e)}
            )

    async def validate(self, content: Any) -> ValidationResult:
        """验证角色声音一致性（异步版本）"""
        return await self._validate_async(content)

    async def _validate_async(self, content: Any) -> ValidationResult:
        """异步验证角色声音一致性"""
        try:
            prompt = f"""
请评估以下章节内容中角色的声音一致性，检查：

1. 角色对话是否符合其性格设定
2. 角色行为是否与之前章节保持一致
3. 角色的语言风格是否统一
4. 角色的情感表达是否合理

章节内容：
{content}

请返回JSON格式的评估结果：
{{
    "dialogue_consistency": 0.8,
    "behavior_consistency": 0.7,
    "language_style": 0.8,
    "emotional_expression": 0.7,
    "average_score": 0.75,
    "feedback": "具体的一致性问题和建议",
    "passed": true,
    "character_issues": ["角色A的对话风格有变化", "角色B的行为不符合设定"]
}}
"""
            
            response = await self.llm_service.generate_async(prompt)
            
            # 解析响应
            import json
            try:
                result = json.loads(response)
                return ValidationResult(
                    passed=result.get("passed", False),
                    score=result.get("average_score", 0.0),
                    feedback=result.get("feedback", ""),
                    details=result
                )
            except json.JSONDecodeError:
                return ValidationResult(
                    passed=False,
                    score=0.0,
                    feedback="验证器响应格式错误",
                    details={"raw_response": response}
                )
                
        except Exception as e:
            return ValidationResult(
                passed=False,
                score=0.0,
                feedback=f"验证过程出错: {str(e)}",
                details={"error": str(e)}
            )