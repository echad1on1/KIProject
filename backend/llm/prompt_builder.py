"""Prompt building utilities."""

from backend.llm.config import GENERATION_TEMPLATE, IMPROVEMENT_TEMPLATE


def build_generation_prompt(source_code: str, filename: str) -> str:
    """Build the prompt for initial test generation."""
    module_name = filename.replace(".py", "")
    
    return f"""Generate pytest unit tests for the following Python code.

Filename: {filename}
Module name: {module_name}
Import: from {module_name} import *

Source code:
{source_code}

IMPORTANT RULES:
1. Test ALL functions with basic cases first
2. Focus on NORMAL behavior, not edge cases yet
3. Use simple assertions
4. Return ONLY valid Python code
5. DO NOT use markdown code blocks
6. DO NOT explain anything

Generate tests for the main functionality. Start simple."""


def build_improvement_prompt(
    source_code: str,
    test_code: str,
    coverage_report: str,
    failed_tests: list,
    passed_tests: list = None
) -> str:
    """Build the prompt for test improvement."""
    module_name = "source"
    
    # Format failed tests nicely
    if failed_tests:
        failed_str = "\n".join([f"  - {t}" for t in failed_tests[:10]])
    else:
        failed_str = "None"
    
    # Extract uncovered lines from coverage report
    uncovered_lines = ""
    if coverage_report:
        for line in coverage_report.split('\n'):
            if 'Missing' in line or '->' in line:
                uncovered_lines += line + "\n"
    
    return f"""IMPROVE the existing pytest tests to achieve BETTER coverage.

Source code:
{source_code}

CURRENT TESTS (DO NOT DELETE WORKING TESTS):
{test_code}

COVERAGE STATUS:
{coverage_report[:300]}

FAILING TESTS (FIX THESE):
{failed_str}

UNCOVERED LINES (ADD TESTS FOR THESE):
{uncovered_lines[:200] if uncovered_lines else 'Check coverage report above'}

IMPORTANT INSTRUCTIONS:
1. DO NOT delete or change any passing tests
2. ONLY fix failing tests or add NEW tests
3. Keep ALL existing imports and setup code
4. Add tests for uncovered lines
5. Return the COMPLETE test code
6. Make sure code is valid Python (no syntax errors!)
7. DO NOT use markdown code blocks
8. DO NOT explain anything

Return only the complete test code."""


def clean_llm_output(text: str) -> str:
    """Clean LLM output by removing markdown formatting."""
    import re
    # Remove markdown code blocks
    text = re.sub(r'^```python\s*', '', text, flags=re.MULTILINE)
    text = re.sub(r'^```\s*', '', text, flags=re.MULTILINE)
    text = re.sub(r'\s*```$', '', text, flags=re.MULTILINE)
    text = re.sub(r'```[a-z]*\s*', '', text)
    text = re.sub(r'```', '', text)
    
    # Remove any remaining markdown artifacts
    text = re.sub(r'^#.*$', '', text, flags=re.MULTILINE)
    
    return text.strip()