from typing import List, Dict, Any, Optional, Sequence
from ..core.memory.base import MemoryLayer

class ContextAssembler:
    """
    The reading hub of the Memory Fabric. It assembles context for AI agents
    by fetching, ranking, and selecting memories from various layers.
    """
    def __init__(self, memory_layers: Sequence[MemoryLayer], config: Optional[Dict[str, Any]] = None):
        self.memory_layers = memory_layers
        self.config = config if config is not None else {}
        self.total_token_budget = self.config.get("totalTokenBudget", 4096)

    def assemble(self, query: str) -> str:
        """
        Assembles the final context string to be injected into an agent's prompt.

        Args:
            query: A string describing the current situation or required information.

        Returns:
            A single string containing the most relevant context.
        """
        print(f"ContextAssembler: Assembling context for query: '{query}'")
        
        all_snippets = self._fetch_all_snippets(query)
        
        # Placeholder for weighting, sorting, and budgeting logic.
        # For now, we will just concatenate all snippets.
        
        final_context = "\n\n".join(
            f"--- From {snippet['source']} ---\n{snippet['content']}" 
            for snippet in all_snippets
        )
        
        print("ContextAssembler: Finished assembly.")
        return final_context

    def _fetch_all_snippets(self, query: str) -> List[Dict[str, Any]]:
        """
        Fetches memory snippets from all registered memory layers in parallel.
        (Note: True parallelism would require async implementation).
        """
        snippets = []
        for layer in self.memory_layers:
            # The name of the layer class is used as the source
            source_name = layer.__class__.__name__
            fetched_items = layer.fetch(query)
            for item in fetched_items:
                snippets.append({
                    "source": source_name,
                    "content": item.get("content", ""),
                    "weight": layer.weight,
                    # other metadata can be added here
                })
        return snippets 

    def update(self, chapter_content: str) -> None:
        """
        Updates the context assembler with new information from a completed chapter.
        """
        for layer in self.memory_layers:
            layer.update(chapter_content)