import json
from typing import List, Dict, Any, Optional
from .base import MemoryLayer
from ...db.models.novel import Chapter
from app.core.agents.character import CharacterAgent
from deepmerge import always_merger

class CharacterLayer(MemoryLayer):
    """
    Maintains a structured, evolving profile for each major character.
    This layer is updated via the CharacterAgent.
    """
    def __init__(self, character_agent: CharacterAgent, initial_profiles: Optional[Dict[str, Any]] = None):
        print("Initializing CharacterLayer...")
        self.agent = character_agent
        self.profiles = initial_profiles if initial_profiles is not None else {}
        print("CharacterLayer initialized.")

    @property
    def weight(self) -> float:
        return 1.1

    def fetch(self, query: str) -> List[Dict[str, Any]]:
        """
        Returns all character profiles as a single memory chunk.
        A more advanced version could select characters relevant to the query.
        """
        print("Fetching from CharacterLayer...")
        if not self.profiles:
            return []
            
        content = json.dumps(self.profiles, indent=2)
        return [{"content": f"**Character Profiles**\n{content}"}]

    def update(self, chapter: Chapter) -> None:
        """
        Updates character profiles using the CharacterAgent to extract new information.
        """
        print(f"Updating CharacterLayer with chapter: '{chapter.title}'")
        
        # We need to know which characters to look for.
        # A simple approach is to use the keys of our current profiles.
        # A better approach would be to run NER on the chapter first.
        known_characters = list(self.profiles.keys())
        if not known_characters:
            # If no characters are known, we can't extract updates for them.
            # We'll need a way to seed initial characters. For now, we can bootstrap.
            print("No known characters to update. Bootstrapping with 'Alina'.")
            known_characters = ["Alina"]

        # 1. Use the agent to extract updates
        character_updates = self.agent.execute(chapter, known_characters)
        
        # 2. Merge updates into existing profiles
        for name, updates in character_updates.items():
            if name not in self.profiles:
                self.profiles[name] = {}
            
            # Use deepmerge to intelligently combine the dictionaries
            self.profiles[name] = always_merger.merge(self.profiles[name], updates)
            print(f"Updated profile for character: {name}")

        print("Character profiles update complete.") 