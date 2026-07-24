from backend.llm.prompt_builder import (
    build_prompt,
    build_improvement_prompt
)

from backend.llm.config import (
    get_coverage_target,
    get_max_iterations
)

from backend.llm.llm_client import call_llm

def generate_tests_with_feedback(source_code):

    target_coverage = get_coverage_target()
    max_iterations = get_max_iterations()

    iteration = 0
    current_tests = ""
    coverage = 0
    iteration_history = []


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
        current_tests = call_llm(prompt)


        # TODO:
        # Run tests and get coverage


        # temporary fake values
        coverage = 90
        uncovered_lines = []
        failed_tests = []

        iteration_history.append(
            {
                "iteration": iteration,
                "test_code": current_tests,
                "coverage_percent": coverage,
                "failed_tests": failed_tests,
                "uncovered_lines": uncovered_lines
            }
        )

        if coverage >= target_coverage:
            break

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
