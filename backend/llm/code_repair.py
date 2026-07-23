import re
from backend.llm.llm_client import call_llm, clean_llm_output
from backend.testrunner.runner import run_tests


def repair_source_code(source_code: str, test_code: str, filename: str = "source_code.py") -> dict:
    """
    Analyzes failed unit tests against buggy source code and generates repaired source code
    where the logic matches specifications and unit tests pass cleanly.
    """

    # First, run current tests to get exact error traceback
    initial_run = run_tests(source_code, test_code, filename)

    if initial_run.get("success", False):
        return {
            "status": "success",
            "message": "No repairs needed. Source code already passes all unit tests.",
            "repaired_source_code": source_code,
            "source_was_repaired": False,
            "improvements": ["All tests passed initially."]
        }

    failed_details = "\n".join(initial_run.get("failed_tests", []))
    raw_output = initial_run.get("raw_output", "")

    prompt = f"""
You are a senior software debugging agent.

The following Python source code ({filename}) contains logic bugs causing unit tests to fail:

--- SOURCE CODE ---
{source_code}

--- TEST CODE ---
{test_code}

--- TEST FAILURE OUTPUT ---
{failed_details}

{raw_output}

YOUR TASK:
1. Fix the bugs in the SOURCE CODE so that all unit tests pass cleanly.
2. Preserve original function names, parameters, class structures, and docstrings.
3. Return ONLY the complete corrected Python source code.
4. Do NOT include markdown formatting or explanations.
"""

    system_message = (
        "You are an expert Python code repair engineer. Fix bugs in source code to pass unit tests."
    )

    repaired_code_raw = call_llm(prompt, system_message=system_message)
    repaired_code = clean_llm_output(repaired_code_raw)

    # Re-test the repaired code
    retested_run = run_tests(repaired_code, test_code, filename)

    return {
        "status": "success" if retested_run.get("success") else "partial_fix",
        "message": "Source code repaired successfully!" if retested_run.get("success") else "Source code was partially repaired.",
        "repaired_source_code": repaired_code,
        "source_was_repaired": True,
        "initial_failed_tests": initial_run.get("failed_tests", []),
        "retested_passed_tests": retested_run.get("passed_tests", []),
        "retested_failed_tests": retested_run.get("failed_tests", []),
        "final_coverage": retested_run.get("coverage_percent", 0.0)
    }
