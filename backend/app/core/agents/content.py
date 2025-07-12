from .base import BaseAgent
from ...services.llm_service import LLMService

class ContentAgent(BaseAgent):
    """
    Generates the full content of a chapter based on a summary and context.
    """
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service

    def execute(self, summary: str, context: str, language: str, word_count_min: int, word_count_max: int) -> str:
        """
        Expands a summary into a full chapter text by calling the LLM.
        """
        print(f"Executing ContentAgent with summary: '{summary}'")
        
        word_count_instruction = f"The chapter should be between {word_count_min} and {word_count_max} words long."
        if word_count_min == word_count_max:
            word_count_instruction = f"The chapter should be exactly {word_count_min} words long."
        elif not word_count_max:
             word_count_instruction = f"The chapter should be at least {word_count_min} words long."


        prompt = f"""
        You are a master storyteller. Your task is to write a compelling, high-quality chapter for a novel.
        Use the provided context and chapter summary as your guide.
        - Write in a clear, literary style.
        - Show, don't just tell.
        - Maintain a consistent tone and voice.
        - {word_count_instruction}
        - The language for the chapter must be: {language}.

        ### Story Context So Far ###
        This is the relevant information about characters, plot, and world state leading up to this chapter.
        {context}
        
        ### This Chapter's Summary ###
        This is the plan for the chapter you must write. Follow it closely.
        {summary}

        ### Full Chapter Content ({language}) ###
        """

        content = self.llm_service.generate_text(prompt, max_tokens=3000)
        
        print(f"Generated content (from LLM): '{content[:100]}...'")
        
        return content 