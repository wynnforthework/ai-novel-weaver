import os
import openai
from dotenv import load_dotenv

class LLMService:
    """
    A service to interact with a Large Language Model (LLM) via OpenRouter.
    
    This class handles API key management and provides a simple interface
    for generating text completions.
    
    To use this service, you need to have an OpenRouter API key.
    1. Create a file named .env in the `backend` directory (if it doesn't exist).
    2. Add the following line to the .env file, replacing the old OPENAI_API_KEY:
       OPENROUTER_API_KEY="your_openrouter_api_key_here"
    
    The .env file is included in .gitignore and will not be committed to git.
    """
    def __init__(self):
        # Construct the path to the .env file located in the `backend` directory
        dotenv_path = os.path.join(os.path.dirname(__file__), '..', '..', '.env')
        # Load environment variables from the specified .env file
        load_dotenv(dotenv_path=dotenv_path)
        
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise ValueError("OPENROUTER_API_KEY not found in environment variables. "
                             "Please set it in the backend/.env file.")
        
        # Initialize the OpenAI client to point to the OpenRouter API
        self.client = openai.OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
            default_headers={
                "HTTP-Referer": "http://localhost:3000", # Can be your app's URL
                "X-Title": "AI Novel Weaver", # Can be your app's name
            },
        )

    def generate_text(self, prompt: str, model: str = "openai/gpt-4o", max_tokens: int = 1500) -> str:
        """
        Generates text using the specified model via OpenRouter.

        Args:
            prompt: The prompt to send to the LLM.
            model: The OpenRouter model identifier (e.g., 'openai/gpt-3.5-turbo', 'google/gemini-pro').
            max_tokens: The maximum number of tokens to generate.

        Returns:
            The generated text as a string.
        """
        print(f"Sending prompt to LLM (model: {model}):\n---\n{prompt[:200]}...\n---")
        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are a world-class novelist."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=max_tokens,
                temperature=0.7,
            )
            content = response.choices[0].message.content
            if content is None:
                return "Error: LLM returned empty content."
            
            print("LLM generation successful.")
            return content.strip()
        except Exception as e:
            print(f"An error occurred while calling the LLM API: {e}")
            return f"Error: Could not generate text due to an API error: {e}" 