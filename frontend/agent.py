import os
import re
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def clean_llm_output(text: str) -> str:
    """
    Entfernt Markdown-Codeblöcke wie ```python ... ```, falls das Modell sie zurückgibt.
    """
    text = text.strip()
    text = re.sub(r"^```python\s*", "", text)
    text = re.sub(r"^```\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


def generate_tests(source_code: str, filename: str) -> str:
    """
    Generiert pytest-Unit-Tests für eine hochgeladene Python-Datei.
    """

    api_key = os.getenv("SAIA_API_KEY")

    if not api_key:
        raise RuntimeError(
            "SAIA_API_KEY fehlt. Bitte API-Key als Environment Variable setzen."
        )

    client = OpenAI(
        api_key=api_key,
        base_url="https://chat-ai.academiccloud.de/v1"
    )

    prompt = f"""
You are an expert Python software testing assistant.

Generate pytest unit tests for the following Python file.

Rules:
- Return ONLY valid Python code.
- Do NOT use markdown.
- Do NOT explain anything.
- Use pytest.
- Keep the tests simple and readable.
- Cover normal cases and edge cases.
- The uploaded file name is: {filename}

Python source code:
{source_code}
"""

    response = client.chat.completions.create(
        model="devstral-2-123b-instruct-2512",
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