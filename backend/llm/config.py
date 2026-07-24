"""LLM configuration."""

from backend.config import config

LLM_MODEL = "devstral-2-123b-instruct-2512"
LLM_BASE_URL = "https://chat-ai.academiccloud.de/v1"
API_KEY = config.SAIA_API_KEY

SYSTEM_PROMPT = """You are an expert Python testing assistant. Generate clean, executable pytest unit tests.

Rules:
- Return ONLY valid Python code
- Do NOT use markdown code blocks
- Do NOT explain anything
- Use pytest framework
- Cover normal cases, edge cases, and error cases
- Import the source module correctly"""

GENERATION_TEMPLATE = """Generate pytest unit tests for the following Python code.

Filename: {filename}

Source code:
{source_code}

Requirements:
- Test all functions thoroughly
- Include edge cases and error cases
- Use pytest fixtures if needed
- Return only the test code"""

IMPROVEMENT_TEMPLATE = """Improve the following pytest tests to achieve better coverage.

Source code:
{source_code}

Current tests:
{test_code}

Coverage report:
{coverage_report}

Failed tests: {failed_tests}

Requirements:
- Fix any failing tests
- Add missing test cases to improve coverage
- Keep the code clean and maintainable
- Return only the improved test code"""

GENERATION_TEMPERATURE = 0.3
IMPROVEMENT_TEMPERATURE = 0.2