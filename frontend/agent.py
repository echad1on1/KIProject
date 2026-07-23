import os
import re
import httpx
from openai import OpenAI


BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")


def clean_llm_output(text: str) -> str:
    """
    Entfernt Markdown-Codeblöcke wie ```python ... ```, falls das Modell sie zurückgibt.
    """
    if not text:
        return ""
    text = text.strip()
    text = re.sub(r"^```python\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"^```\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


def generate_tests(source_code: str, filename: str) -> str:
    """
    Generiert pytest-Unit-Tests für eine hochgeladene Python-Datei.
    Versucht zuerst die Kommunikation mit dem FastAPI-Backend. Falls unerreichbar,
    erfolgt ein Fallback auf direkte LLM-Generierung.
    """
    # 1. Versuche Backend API Call
    try:
        response = httpx.post(
            f"{BACKEND_URL}/generate-tests",
            json={"code": source_code, "filename": filename, "language": "python"},
            timeout=30.0
        )
        if response.status_code == 200:
            data = response.json()
            if "final_test_code" in data:
                return clean_llm_output(data["final_test_code"])
    except Exception as api_err:
        print(f"[Frontend Agent] Backend API fast-path failed ({api_err}), falling back to direct LLM call.")

    # 2. Direct LLM Call Fallback
    api_key = os.getenv("SAIA_API_KEY") or os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("SAIA_BASE_URL", "https://chat-ai.academiccloud.de/v1")
    model = os.getenv("SAIA_MODEL", "devstral-2-123b-instruct-2512")

    if not api_key:
        # Emergency Mock mode if no key available
        return clean_llm_output(f"""import pytest
from {filename.replace('.py', '')} import *

def test_example_fallback():
    assert True
""")

    client = OpenAI(
        api_key=api_key,
        base_url=base_url
    )

    prompt = f"""
You are an expert Python software testing assistant.

Generate pytest unit tests for the following Python file.

Rules:
- Return ONLY valid Python code.
- Do NOT use markdown.
- Do NOT explain anything.
- Use pytest.
- Cover normal cases and edge cases.
- The uploaded file name is: {filename}

Python source code:
{source_code}
"""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": "You generate clean and executable pytest unit tests."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    test_code = response.choices[0].message.content
    return clean_llm_output(test_code)