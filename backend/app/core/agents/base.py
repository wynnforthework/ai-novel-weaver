from abc import ABC, abstractmethod
from ...services.llm_service import LLMService
from ..model_selection.model_selector import ModelSelector

class BaseAgent(ABC):
    """
    Abstract base class for all agents in the system.
    Provides common functionality like model selection.
    """
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service
        self.model_selector = ModelSelector(llm_service)

    @abstractmethod
    def execute(self, *args, **kwargs):
        """
        The main method that executes the agent's task.
        """
        pass 