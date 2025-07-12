from abc import ABC, abstractmethod

class BaseAgent(ABC):
    """
    Abstract base class for all agents in the system.
    """

    @abstractmethod
    def execute(self, *args, **kwargs):
        """
        The main method that executes the agent's task.
        """
        pass 