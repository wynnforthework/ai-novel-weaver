from abc import ABC, abstractmethod
from ...services.llm_service import LLMService

class BaseAgent(ABC):
    """
    Abstract base class for all agents in the system.
    """
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service

    @abstractmethod
    def execute(self, *args, **kwargs):
        """
        The main method that executes the agent's task.
        """
        pass 