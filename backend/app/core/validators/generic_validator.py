from typing import Dict, Any
from .base import BaseValidator, ValidationResult
from ...services.llm_service import LLMService


class GenericValidator(BaseValidator):
    """
    通用内容验证器，检查章节内容的基本质量
    """
    
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service
        self.name = "GenericValidator"
    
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
        """验证内容质量（异步版本）"""
        return await self._validate_async(content)

    async def _validate_async(self, content: Any) -> ValidationResult:
        """异步验证内容质量"""
        try:
            prompt = f"""
请评估以下章节内容的质量，从以下几个方面进行评分（0-1分）：

1. 语言流畅度
2. 情节连贯性
3. 人物刻画
4. 场景描述
5. 整体可读性

章节内容：
{content}

请返回JSON格式的评估结果：
{{
    "language_fluency": 0.8,
    "plot_coherence": 0.7,
    "character_development": 0.6,
    "scene_description": 0.8,
    "overall_readability": 0.7,
    "average_score": 0.72,
    "feedback": "具体的改进建议",
    "passed": true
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