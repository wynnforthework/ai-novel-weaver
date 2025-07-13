import re
from typing import Optional
import json

def extract_json_from_string(s: str) -> Optional[dict]:
    """
    Extracts a JSON object from a string, even if it's embedded in other text
    or markdown code blocks. It looks for markdown code blocks first, then falls
    back to the first '{' and last '}'.
    """
    # Look for a markdown code block `json ... ```
    match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", s, re.DOTALL)
    if match:
        json_str = match.group(1)
    else:
        # Fallback to finding the first '{' and the last '}'
        try:
            start = s.index('{')
            end = s.rindex('}') + 1
            json_str = s[start:end]
        except ValueError:
            return None

    try:
        return json.loads(json_str)
    except json.JSONDecodeError:
        return None 