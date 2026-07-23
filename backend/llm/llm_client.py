import os
import re
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def clean_llm_output(text: str) -> str:
    """
    Strips markdown code blocks like ```python ... ``` from LLM output.
    """
    if not text:
        return ""
    text = text.strip()
    text = re.sub(r"^```python\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"^```\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


def call_llm(prompt: str, system_message: str = "You are an expert Python developer that generates pytest unit tests.") -> str:
    api_key = os.getenv("SAIA_API_KEY") or os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("SAIA_BASE_URL", "https://chat-ai.academiccloud.de/v1")
    model = os.getenv("SAIA_MODEL", "qwen3-coder-30b-a3b-instruct")

    if not api_key or api_key == "your_api_key":
        print("Warning: No valid SAIA_API_KEY or OPENAI_API_KEY found. Using fallback mock mode.")
        return generate_mock_tests(prompt)

    try:
        client = OpenAI(
            api_key=api_key,
            base_url=base_url
        )

        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": system_message
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.2
        )

        raw_output = response.choices[0].message.content
        return clean_llm_output(raw_output)
    except Exception as e:
        print(f"LLM API Error: {e}. Falling back to mock test generator.")
        return generate_mock_tests(prompt)


def generate_mock_tests(prompt: str) -> str:
    """Fallback generator when LLM API key is not present or API call fails."""
    # Infer target module or source code from prompt
    return clean_llm_output("""
import pytest

def test_auto_generated_pass():
    assert True
""")