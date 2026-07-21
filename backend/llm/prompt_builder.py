def build_prompt(source_code):
    prompt = f"""
You are an expert software testing engineer.

Your task is to generate complete pytest unit tests
for the following Python code.

Requirements:
- Use pytest.
- Test normal cases.
- Test edge cases.
- Use clear assertions.
- Return only valid Python test code.
- Do not include explanations.

SOURCE CODE:

{source_code}
"""

    return prompt

def build_improvement_prompt(
        source_code,
        previous_tests,
        coverage_percent,
        uncovered_lines,
        failed_tests
):

    prompt = f"""
You are an expert Python developer improving an existing pytest test suite.

The goal is to increase test coverage while keeping all existing correct tests.

Here is the original source code:

{source_code}


Here are the tests generated in the previous iteration:

{previous_tests}


Current test coverage:
{coverage_percent}%


The following lines are not covered:

{uncovered_lines}


The following tests failed:

{failed_tests}


Your task:
- Improve the existing pytest test suite.
- Add missing test cases.
- Cover uncovered code paths.
- Fix failing tests.
- Keep tests that are already correct.
- Return ONLY valid Python code.
- Do NOT include explanations or markdown.

Return the complete improved test suite.
"""

    return prompt
