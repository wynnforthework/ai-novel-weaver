from .base import BaseAgent
from app.services.llm_service import LLMService

class SummaryAgent(BaseAgent):
    """
    Generates a detailed summary for a single chapter based on an arc outline and context.
    """
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service

    def execute(self, arc_outline: str, context: str) -> str:
        """
        Creates a chapter summary by calling the LLM.
        """
        print(f"Executing SummaryAgent with arc outline: '{arc_outline}'")

        prompt = f"""
        You are a planning agent for a novelist AI. Your task is to write a detailed, one-paragraph summary for the upcoming chapter.
        This summary will be passed to a "ContentAgent" who will write the full chapter based on it.
        Provide a clear and compelling summary that logically follows from the context and moves the plot forward.

        ### Story Context So Far ###
        {context}
        
        ### Current Plot Arc Outline ###
        {arc_outline}

        ### Task ###
        Write the summary for the *next* chapter now.
        """

        summary = self.llm_service.generate_text(prompt, max_tokens=250)
        
        print(f"Generated summary (from LLM): '{summary}'")

        return summary 