from abc import ABC, abstractmethod
from pydantic import BaseModel
from typing import Any

class ValidationResult(BaseModel):
    """
    A standard data structure for returning the result of a validation check.
    """
    passed: bool
    reason: str

class BaseValidator(ABC):
    """
    Abstract base class for all validator agents.
    """
    @abstractmethod
    def execute(self, *args, **kwargs) -> ValidationResult:
        """
        Executes the validation check.
        
        Returns:
            A ValidationResult object indicating whether the check passed and why.
        """
        pass 