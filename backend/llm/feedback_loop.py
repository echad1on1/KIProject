import re

from backend.llm.prompt_builder import (
    build_prompt,
    build_improvement_prompt
)

from backend.llm.config import (
    get_coverage_target,
    get_max_iterations
)

from backend.llm.llm_client import call_llm
from backend.testrunner.runner import run_tests


def _clean_llm_output(text: str) -> str:
    """
    Manche Modelle wickeln den Code trotz Anweisung in Markdown-Codeblöcke
    (```python ... ```). Die entfernen wir, sonst schlägt compile() fehl.
    """
    text = text.strip()
    text = re.sub(r"^```(?:python)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


def generate_tests_with_feedback(source_code):

    target_coverage = get_coverage_target()
    max_iterations = get_max_iterations()

    # Fail fast: wenn der eingereichte Quellcode selbst nicht kompiliert,
    # macht es keinen Sinn, überhaupt einen LLM-Call zu starten.
    try:
        compile(source_code, "source_code.py", "exec")
    except SyntaxError as e:
        return {
            "status": "error",
            "error_type": "syntax_error",
            "message": (
                f"Der eingereichte Code enthält einen Syntaxfehler "
                f"in Zeile {e.lineno}: {e.msg}"
            ),
        }

    iteration = 0
    current_tests = ""
    coverage = 0.0
    uncovered_lines = []
    failed_tests = []
    iteration_history = []
    last_result = None

    while iteration < max_iterations:

        iteration += 1

        print(f"Iteration {iteration}")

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
        try:
            raw_output = call_llm(prompt)
        except Exception as e:
            return {
                "status": "error",
                "error_type": "llm_error",
                "message": f"Fehler beim Aufruf des LLM: {e}",
                "iterations": iteration_history,
                "total_iterations": iteration - 1,
            }

        current_tests = _clean_llm_output(raw_output)

        # Run the generated tests against the real source code (P2's module)
        # and measure actual coverage instead of faking it.
        result = run_tests(source_code, current_tests)
        last_result = result

        if result["syntax_errors"]:
            # LLM-generated test code didn't compile. Feed the error back
            # as a "failed test" so the next prompt can fix it.
            coverage = 0.0
            uncovered_lines = []
            failed_tests = [
                f"SyntaxError in generated tests: "
                f"{result['syntax_errors']['message']} "
                f"(line {result['syntax_errors']['line_number']})"
            ]
        elif result["timeout_expired"]:
            coverage = 0.0
            uncovered_lines = []
            failed_tests = [
                "Timeout: Testausführung hat zu lange gedauert "
                "(Endlosschleife im generierten Test oder Quellcode vermutet)."
            ]
        else:
            coverage = result["coverage_percent"]
            uncovered_lines = result["uncovered_lines"]
            failed_tests = result["failed_tests"]

        iteration_history.append(
            {
                "iteration": iteration,
                "test_code": current_tests,
                "coverage_percent": coverage,
                "failed_tests": failed_tests,
                "uncovered_lines": uncovered_lines
            }
        )

        if coverage >= target_coverage and not failed_tests:
            break

    # Persistent timeout even after the LLM had chances to fix it
    if last_result is not None and last_result["timeout_expired"]:
        return {
            "status": "timeout",
            "message": (
                "Die Testausführung ist auch nach mehreren Versuchen "
                "in ein Timeout gelaufen."
            ),
            "iterations": iteration_history,
            "total_iterations": iteration,
        }

    # LLM never managed to produce syntactically valid test code
    if last_result is not None and last_result["syntax_errors"]:
        return {
            "status": "error",
            "error_type": "llm_error",
            "message": (
                "Der KI-generierte Testcode enthält auch nach mehreren "
                "Versuchen noch Syntaxfehler."
            ),
            "iterations": iteration_history,
            "total_iterations": iteration,
        }

    return {
        "status": "success",
        "final_test_code": current_tests,
        "coverage_percent": coverage,
        "iterations": iteration_history,
        "total_iterations": iteration
    }

if __name__ == "__main__":

    result = generate_tests_with_feedback(
        "def add(a,b): return a+b"
    )

    print(result)
