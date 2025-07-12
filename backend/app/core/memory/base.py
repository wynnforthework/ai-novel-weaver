from abc import ABC, abstractmethod
from typing import Any, List, Dict

class MemoryLayer(ABC):
    """
    Abstract base class for all memory layers in the Memory Fabric.
    Defines the standard interface for fetching and updating memories.
    """

    @property
    @abstractmethod
    def weight(self) -> float:
        """
        The default weight of this memory layer, used for ranking during
        context assembly.
        """
        pass

    @abstractmethod
    def fetch(self, query: str) -> List[Dict[str, Any]]:
        """
        Fetches relevant memory snippets based on a query.
        """
        pass

    @abstractmethod
    def update(self, chapter_content: str, metadata: Dict[str, Any]) -> None:
        """
        Updates the memory layer with new information from a completed chapter.
        """
        pass 