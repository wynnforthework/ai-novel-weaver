import json
from typing import List, Dict, Any, Optional
from .base import MemoryLayer
from ...db.models.novel import Chapter
from app.core.agents.world_state import WorldStateAgent

class WorldStateLayer(MemoryLayer):
    """
    Maintains a structured, evolving database of facts about the story world.
    This layer is updated via an agent, not by direct content injection.
    """
    def __init__(self, world_state_agent: WorldStateAgent, initial_state: Optional[Dict[str, Any]] = None):
        print("Initializing WorldStateLayer...")
        self.agent = world_state_agent
        self.state = initial_state if initial_state is not None else {
            "locations": [], "items": [], "lore": [], "factions": []
        }
        print("WorldStateLayer initialized.")

    @property
    def weight(self) -> float:
        return 1.2

    def fetch(self, query: str) -> List[Dict[str, Any]]:
        """
        Returns the entire world state as a single memory chunk.
        A more advanced implementation could filter facts based on the query.
        """
        print("Fetching from WorldStateLayer...")
        if not any(self.state.values()):
            return [] # Return nothing if the state is empty
            
        # Format the state as a pretty JSON string for the context
        content = json.dumps(self.state, indent=2)
        return [{"content": f"**World State Facts**\n{content}"}]

    def update(self, chapter: Chapter) -> None:
        """
        Updates the world state by using the WorldStateAgent to extract
        new facts from the chapter and merging them.
        """
        print(f"Updating WorldStateLayer with chapter: '{chapter.title}'")
        
        # 1. Use the agent to extract new facts
        new_facts = self.agent.execute(chapter)
        if not new_facts:
            print("No new facts to update in World State.")
            return

        # 2. Merge the new facts into the existing state
        for key, value_list in new_facts.items():
            if key in self.state and isinstance(value_list, list):
                # Simple merge: just extend the list.
                # A more robust implementation would handle duplicates.
                self.state[key].extend(value_list)
        
        print(f"World State updated with new facts: {list(new_facts.keys())}") 