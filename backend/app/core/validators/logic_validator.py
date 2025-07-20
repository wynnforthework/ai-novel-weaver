from typing import Dict, Any
from .base import BaseValidator, ValidationResult
from ...services.llm_service import LLMService


class LogicValidator(BaseValidator):
    """
    逻辑一致性验证器，检查章节内容的逻辑合理性
    """
    
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service
        self.name = "LogicValidator"
    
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
        """验证逻辑一致性（异步版本）"""
        return await self._validate_async(content)

    async def _validate_async(self, content: Any) -> ValidationResult:
        """异步验证逻辑一致性"""
        try:
            prompt = f"""
请评估以下章节内容的逻辑一致性，检查：

1. 情节发展是否合理
2. 因果关系是否清晰
3. 时间线是否一致
4. 角色动机是否合理
5. 事件发生是否符合逻辑

章节内容：
{content}

请返回JSON格式的评估结果：
{{
    "plot_logic": 0.8,
    "causality": 0.7,
    "timeline_consistency": 0.8,
    "character_motivation": 0.7,
    "event_logic": 0.8,
    "average_score": 0.76,
    "feedback": "具体的逻辑问题和建议",
    "passed": true,
    "logic_issues": ["时间线不一致", "角色动机不明确"]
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