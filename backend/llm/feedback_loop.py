"""Feedback loop for iterative test generation."""

from backend.llm.llm_client import call_llm, clean_llm_output
from backend.llm.prompt_builder import build_generation_prompt, build_improvement_prompt
from backend.testrunner.runner import run_tests
from backend.config import config


def run_feedback_loop(
    source_code: str,
    filename: str = "unknown.py",
    max_iterations: int = None,
    coverage_target: float = None
) -> dict:
    """Run the iterative feedback loop for test generation."""
    if max_iterations is None:
        max_iterations = config.MAX_ITERATIONS
    
    if coverage_target is None:
        coverage_target = config.COVERAGE_TARGET
    
    print(f"\n{'='*50}")
    print(f"FEEDBACK LOOP STARTED")
    print(f"File: {filename}")
    print(f"Max iterations: {max_iterations}, Target: {coverage_target}%")
    print(f"{'='*50}\n")
    
    iterations = []
    current_test_code = None
    best_coverage = 0
    best_test_code = None
    best_iteration = 0
    
    try:
        for iteration in range(1, max_iterations + 1):
            print(f"\n[{iteration}/{max_iterations}] ", end="")
            
            if iteration == 1:
                print("Generating initial tests...")
                prompt = build_generation_prompt(source_code, filename)
                raw_response = call_llm(prompt, temperature=0.3)
                current_test_code = clean_llm_output(raw_response)
            else:
                if iterations and iterations[-1].get("coverage_percent", 0) >= coverage_target:
                    print(f"Target {coverage_target}% reached!")
                    break
                
                print("Improving tests...")
                prev = iterations[-1]
                
                prompt = build_improvement_prompt(
                    source_code=source_code,
                    test_code=current_test_code,
                    coverage_report=prev.get("coverage_report", ""),
                    failed_tests=prev.get("failed_tests", []),
                    passed_tests=prev.get("passed_tests", [])
                )
                
                raw_response = call_llm(prompt, temperature=0.2)
                new_test_code = clean_llm_output(raw_response)
                
                validation_result = run_tests(source_code, new_test_code, filename)
                new_coverage = validation_result.get("coverage_percent", 0)
                old_coverage = prev.get("coverage_percent", 0)
                
                if validation_result.get("syntax_errors"):
                    print(f"   ✗ Syntax error - keeping previous")
                    test_result = run_tests(source_code, current_test_code, filename)
                elif new_coverage > old_coverage:
                    print(f"   ✓ Coverage: {old_coverage}% → {new_coverage}%")
                    current_test_code = new_test_code
                    test_result = validation_result
                else:
                    print(f"   - Coverage unchanged: {old_coverage}%")
                    test_result = run_tests(source_code, current_test_code, filename)
            
            if iteration == 1:
                test_result = run_tests(source_code, current_test_code, filename)
            
            coverage = test_result.get("coverage_percent", 0)
            passed = test_result.get("passed_tests", [])
            failed = test_result.get("failed_tests", [])
            
            print(f"   Coverage: {coverage}% | Passed: {len(passed)} | Failed: {len(failed)}")
            
            iteration_data = {
                "iteration": iteration,
                "test_code": current_test_code,
                "coverage_percent": coverage,
                "passed_tests": passed,
                "failed_tests": failed,
                "coverage_report": test_result.get("full_output", "")
            }
            iterations.append(iteration_data)
            
            if coverage > best_coverage:
                best_coverage = coverage
                best_test_code = current_test_code
                best_iteration = iteration
            
            if coverage >= coverage_target:
                print(f"\n✓ Target {coverage_target}% reached in {iteration} iterations!")
                break
            
            if iteration >= 2:
                prev_coverage = iterations[-2].get("coverage_percent", 0)
                if coverage <= prev_coverage:
                    print(f"\n- Plateau reached at {coverage}%")
                    if best_test_code and best_coverage > coverage:
                        print(f"  Using best version: {best_coverage}% (iteration {best_iteration})")
                        current_test_code = best_test_code
                        coverage = best_coverage
                    break
        
        if iterations:
            final_coverage = iterations[-1].get("coverage_percent", 0)
            final_test = iterations[-1].get("test_code", current_test_code)
        else:
            final_coverage = 0
            final_test = current_test_code or ""
        
        if best_test_code and best_coverage > final_coverage:
            final_test = best_test_code
            final_coverage = best_coverage
        
        print(f"\n{'='*50}")
        print(f"FINAL: {final_coverage}% coverage after {len(iterations)} iterations")
        print(f"{'='*50}\n")
        
        if final_coverage >= coverage_target:
            status = "success"
            message = f"Target coverage {coverage_target}% achieved"
        elif final_coverage >= 50:
            status = "partial"
            message = f"Reached {final_coverage}% coverage after {len(iterations)} iterations"
        else:
            status = "error"
            message = f"Only {final_coverage}% coverage achieved"
        
        return {
            "status": status,
            "final_test_code": final_test or "",
            "coverage_percent": final_coverage,
            "total_iterations": len(iterations),
            "iterations": iterations,
            "message": message,
            "error": None if status != "error" else "Coverage too low"
        }
        
    except Exception as e:
        print(f"ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return {
            "status": "error",
            "final_test_code": best_test_code or current_test_code or "",
            "coverage_percent": best_coverage,
            "total_iterations": len(iterations),
            "iterations": iterations,
            "message": "Feedback loop failed",
            "error": str(e)
        }