from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass
from enum import Enum
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class AgentType(Enum):
    """Agent类型枚举"""
    PLANNING = "planning"
    CREATION = "creation"
    VALIDATOR = "validator"
    MEMORY = "memory"
    EVALUATION = "evaluation"

class ValidationResult(Enum):
    """校验结果枚举"""
    PASS = "pass"
    FAIL = "fail"
    NEEDS_IMPROVEMENT = "needs_improvement"

@dataclass
class AgentResult:
    """Agent执行结果"""
    success: bool
    content: Any
    feedback: Optional[str] = None
    score: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None
    validation_result: Optional[ValidationResult] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

@dataclass
class AgentContext:
    """Agent执行上下文"""
    novel_id: int
    current_volume: Optional[int] = None
    current_arc: Optional[int] = None
    current_chapter: Optional[int] = None
    memory_fabric: Optional[Any] = None
    target_word_count: Optional[int] = None
    current_word_count: Optional[int] = None
    additional_context: Optional[Dict[str, Any]] = None
    
    def __post_init__(self):
        if self.additional_context is None:
            self.additional_context = {}

class BaseAgent(ABC):
    """基础Agent类"""
    
    def __init__(self, agent_type: AgentType, name: str):
        self.agent_type = agent_type
        self.name = name
        self.created_at = datetime.now()
        self.execution_count = 0
        self.logger = logging.getLogger(f"agent.{name}")
    
    @abstractmethod
    async def execute(self, context: AgentContext, **kwargs) -> AgentResult:
        """执行Agent的核心逻辑"""
        pass
    
    async def run(self, context: AgentContext, **kwargs) -> AgentResult:
        """运行Agent，包含日志记录和错误处理"""
        self.execution_count += 1
        self.logger.info(f"开始执行 {self.name} (第{self.execution_count}次)")
        
        try:
            result = await self.execute(context, **kwargs)
            
            if result.success:
                self.logger.info(f"{self.name} 执行成功")
            else:
                self.logger.warning(f"{self.name} 执行失败: {result.feedback}")
                
            return result
            
        except Exception as e:
            self.logger.error(f"{self.name} 执行异常: {str(e)}")
            return AgentResult(
                success=False,
                content=None,
                feedback=f"Agent执行异常: {str(e)}"
            )
    
    def get_stats(self) -> Dict[str, Any]:
        """获取Agent统计信息"""
        return {
            "name": self.name,
            "type": self.agent_type.value,
            "created_at": self.created_at.isoformat(),
            "execution_count": self.execution_count
        }

class ValidatorAgent(BaseAgent):
    """校验Agent基类"""
    
    def __init__(self, name: str):
        super().__init__(AgentType.VALIDATOR, name)
        self.validation_threshold = 0.7  # 默认校验阈值
    
    @abstractmethod
    async def validate(self, content: Any, context: AgentContext) -> AgentResult:
        """校验内容"""
        pass
    
    async def execute(self, context: AgentContext, content: Any = None, **kwargs) -> AgentResult:
        """执行校验"""
        if content is None:
            return AgentResult(
                success=False,
                content=None,
                feedback="校验内容不能为空"
            )
        
        return await self.validate(content, context)

class CreationAgent(BaseAgent):
    """创作Agent基类"""
    
    def __init__(self, name: str):
        super().__init__(AgentType.CREATION, name)
    
    @abstractmethod
    async def create(self, context: AgentContext, **kwargs) -> AgentResult:
        """创作内容"""
        pass
    
    async def execute(self, context: AgentContext, **kwargs) -> AgentResult:
        """执行创作"""
        return await self.create(context, **kwargs)

class MemoryAgent(BaseAgent):
    """记忆管理Agent基类"""
    
    def __init__(self, name: str):
        super().__init__(AgentType.MEMORY, name)
    
    @abstractmethod
    async def update_memory(self, content: Any, context: AgentContext) -> AgentResult:
        """更新记忆"""
        pass
    
    async def execute(self, context: AgentContext, content: Any = None, **kwargs) -> AgentResult:
        """执行记忆更新"""
        return await self.update_memory(content, context)

class EvaluationAgent(BaseAgent):
    """评估Agent基类"""
    
    def __init__(self, name: str):
        super().__init__(AgentType.EVALUATION, name)
    
    @abstractmethod
    async def evaluate(self, content: Any, context: AgentContext) -> AgentResult:
        """评估内容"""
        pass
    
    async def execute(self, context: AgentContext, content: Any = None, **kwargs) -> AgentResult:
        """执行评估"""
        return await self.evaluate(content, context)

class PlanningAgent(BaseAgent):
    """规划Agent基类"""
    
    def __init__(self, name: str):
        super().__init__(AgentType.PLANNING, name)
    
    @abstractmethod
    async def plan(self, context: AgentContext, **kwargs) -> AgentResult:
        """制定规划"""
        pass
    
    async def execute(self, context: AgentContext, **kwargs) -> AgentResult:
        """执行规划"""
        return await self.plan(context, **kwargs) 