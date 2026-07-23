from backend.llm.prompt_builder import (
    build_prompt,
    build_improvement_prompt
)

from backend.llm.config import (
    get_coverage_target,
    get_max_iterations
)

from backend.llm.llm_client import call_llm, clean_llm_output
from backend.testrunner.runner import run_tests


def generate_tests_with_feedback(source_code: str, filename: str = "source_code.py") -> dict:
    target_coverage = get_coverage_target()
    max_iterations = get_max_iterations()

    iteration = 0
    current_tests = ""
    coverage = 0.0
    uncovered_lines = []
    failed_tests = []
    iteration_history = []
    best_test_code = ""
    best_coverage = -1.0

    while iteration < max_iterations:
        iteration += 1
        print(f"[Feedback Loop] Iteration {iteration}/{max_iterations}")

        if iteration == 1:
            prompt = build_prompt(source_code)
        else:
            prompt = build_improvement_prompt(
                source_code,
                current_tests,
                coverage,
                uncovered_lines,
                failed_tests
            )

        # Send prompt to LLM
        llm_response = call_llm(prompt)
        current_tests = clean_llm_output(llm_response)

        # Run tests against actual test runner
        test_run = run_tests(source_code, current_tests, filename)

        if test_run.get("syntax_errors"):
            failed_tests = [f"SyntaxError: {test_run['syntax_errors']['message']} at line {test_run['syntax_errors']['line_number']}"]
            coverage = 0.0
            uncovered_lines = []
        else:
            coverage = test_run.get("coverage_percent", 0.0)
            uncovered_lines = test_run.get("uncovered_lines", [])
            failed_tests = test_run.get("failed_tests", [])

        if coverage > best_coverage and not test_run.get("syntax_errors"):
            best_coverage = coverage
            best_test_code = current_tests

        iteration_history.append(
            {
                "iteration": iteration,
                "test_code": current_tests,
                "coverage_percent": coverage,
                "failed_tests": failed_tests,
                "uncovered_lines": uncovered_lines,
                "passed_tests": test_run.get("passed_tests", [])
            }
        )

        # Stop early if coverage target reached and no tests failing
        if coverage >= target_coverage and len(failed_tests) == 0:
            print(f"[Feedback Loop] Target coverage {target_coverage}% achieved at iteration {iteration}.")
            break

    final_code = best_test_code if best_test_code else current_tests

    return {
        "status": "success",
        "final_test_code": final_code,
        "coverage_percent": best_coverage if best_coverage >= 0 else coverage,
        "iterations": iteration_history,
        "total_iterations": iteration,
        "uncovered_lines": uncovered_lines,
        "failed_tests": failed_tests
    }


if __name__ == "__main__":
    result = generate_tests_with_feedback(
        "def add(a, b): return a + b",
        "calculator.py"
    )
    print(result)

