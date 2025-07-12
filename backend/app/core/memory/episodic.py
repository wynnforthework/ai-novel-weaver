from typing import List, Dict, Any
from .base import MemoryLayer
from ...db.models.novel import Chapter

class EpisodicLayer(MemoryLayer):
    """
    Maintains short-term memory of the most recent chapters to ensure
    plot coherence.
    """
    def __init__(self, recent_chapters: List[Chapter], window_size: int = 3):
        self._chapters = recent_chapters
        self.window_size = window_size

    @property
    def weight(self) -> float:
        return 1.5

    def fetch(self, query: str) -> List[Dict[str, Any]]:
        """
        Returns the content of the most recent chapters.
        The query is ignored for this layer as it always returns recent history.
        """
        print(f"Fetching from EpisodicLayer... found {len(self._chapters)} chapters.")
        
        # Return the last `window_size` chapters, oldest first.
        recent = self._chapters[-self.window_size:]
        
        return [
            {"content": f"**Recent Chapter: {ch.title}**\n{ch.summary}\n\n{ch.content}", "version": ch.version}
            for ch in recent
        ]

    def update(self, chapter: Chapter) -> None:
        """
        Adds a new chapter to the memory, maintaining the sliding window.
        """
        print(f"Updating EpisodicLayer with new chapter: '{chapter.title}'")
        self._chapters.append(chapter)
        # Ensure the list doesn't grow indefinitely
        while len(self._chapters) > self.window_size:
            self._chapters.pop(0)

    def get_all_chapters(self) -> List[Chapter]:
        return self._chapters 