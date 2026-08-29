"""LLM client for AI API calls, with optional demo/mock mode."""

import re
from typing import Optional

from backend.llm.config import (
    API_KEY,
    LLM_BASE_URL,
    LLM_MODEL,
    SYSTEM_PROMPT,
    GENERATION_TEMPERATURE,
    IMPROVEMENT_TEMPERATURE,
)
from backend.config import config

# Only import OpenAI when not using mock to avoid import errors in offline/demo mode
OpenAI = None
if not config.USE_MOCK_LLM:
    try:
        from openai import OpenAI as _OpenAI
        OpenAI = _OpenAI
    except Exception:
        OpenAI = None


def _real_call_llm(prompt: str, temperature: Optional[float] = None) -> str:
    """Call the real LLM API with the given prompt."""
    if not API_KEY:
        raise RuntimeError("SAIA_API_KEY is missing. Please set it in .env file or enable mock mode (USE_MOCK_LLM=true).")
    
    if OpenAI is None:
        raise RuntimeError("OpenAI client is not available in this environment.")
    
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


# Simple deterministic mock LLM for demo mode
def _mock_call_llm(prompt: str, temperature: Optional[float] = None) -> str:
    """Return deterministic pytest test code for known demo code (calculator).
    For other inputs return a minimal test file that asserts True to keep the flow working.
    """
    # If prompt includes filename or calculator code, return tests for calculator
    if "calculator" in prompt.lower() or "def add" in prompt.lower() or "Filename: calculator.py" in prompt:
        return (
"import pytest\nfrom calculator import add, subtract, multiply, divide\n\n"
"def test_add():\n    assert add(1, 2) == 3\n    assert add(-1, 1) == 0\n\n"
"def test_subtract():\n    assert subtract(5, 3) == 2\n    assert subtract(0, 5) == -5\n\n"
"def test_multiply():\n    assert multiply(3, 4) == 12\n    assert multiply(0, 5) == 0\n\n"
"def test_divide():\n    assert divide(6, 2) == 3\n    with pytest.raises(ValueError):\n        divide(1, 0)\n"
        )
    # Improvement prompts: just return same tests
    if "improve" in prompt.lower() or "coverage report" in prompt.lower():
        return _mock_call_llm(prompt)

    # Generic fallback: trivial test
    return "def test_placeholder():\n    assert True\n"


def call_llm(prompt: str, temperature: Optional[float] = None) -> str:
    """Public call_llm that routes to mock or real implementation based on config."""
    if config.USE_MOCK_LLM:
        return _mock_call_llm(prompt, temperature)
    return _real_call_llm(prompt, temperature)


def clean_llm_output(text: str) -> str:
    """Remove markdown code blocks from LLM output."""
    text = re.sub(r'^```python\s*', '', text, flags=re.MULTILINE)
    text = re.sub(r'^```\s*', '', text, flags=re.MULTILINE)
    text = re.sub(r'\s*```$', '', text, flags=re.MULTILINE)
    text = re.sub(r'```[a-z]*\s*', '', text)
    text = re.sub(r'```', '', text)
    return text.strip()