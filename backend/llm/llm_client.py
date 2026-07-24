"""LLM client for AI API calls."""

import re
from openai import OpenAI
from backend.llm.config import (
    API_KEY,
    LLM_BASE_URL,
    LLM_MODEL,
    SYSTEM_PROMPT,
    GENERATION_TEMPERATURE,
    IMPROVEMENT_TEMPERATURE
)


def call_llm(prompt: str, temperature: float = None) -> str:
    """Call the LLM API with the given prompt."""
    if not API_KEY:
        raise RuntimeError("SAIA_API_KEY is missing. Please set it in .env file.")
    
    if temperature is None:
        temperature = GENERATION_TEMPERATURE
    
    try:
        client = OpenAI(api_key=API_KEY, base_url=LLM_BASE_URL)
        
        response = client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            temperature=temperature,
            max_tokens=2000
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        raise RuntimeError(f"LLM API call failed: {str(e)}") from e


def clean_llm_output(text: str) -> str:
    """Remove markdown code blocks from LLM output."""
    text = re.sub(r'^```python\s*', '', text, flags=re.MULTILINE)
    text = re.sub(r'^```\s*', '', text, flags=re.MULTILINE)
    text = re.sub(r'\s*```$', '', text, flags=re.MULTILINE)
    text = re.sub(r'```[a-z]*\s*', '', text)
    text = re.sub(r'```', '', text)
    return text.strip()