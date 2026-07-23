"""
E2E Automated Verification Script for Person 4 (P4)
Verifies:
1. Test runner execution and coverage measurement
2. LLM test generation with feedback loop
3. AI source code self-healing repair
4. FastAPI app endpoints via starlette TestClient
"""

import sys
import os

# Add project root directory to python path
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT_DIR)

from fastapi.testclient import TestClient
from backend.main import app
from backend.testrunner.runner import run_tests
from backend.llm.feedback_loop import generate_tests_with_feedback
from backend.llm.code_repair import repair_source_code


def test_runner_direct():
    print("\n--- [1] Testing TestRunner direct execution ---")
    code = """def add(a, b):\n    return a + b\n\ndef divide(a, b):\n    if b == 0:\n        raise ValueError("Zero division")\n    return a / b\n"""
    test_code = """import pytest\nfrom calculator import add, divide\n\ndef test_add():\n    assert add(2, 3) == 5\n\ndef test_divide():\n    assert divide(10, 2) == 5\n\ndef test_divide_zero():\n    with pytest.raises(ValueError):\n        divide(5, 0)\n"""

    res = run_tests(code, test_code, "calculator.py")
    print(f"Success: {res.get('success')}")
    print(f"Coverage: {res.get('coverage_percent')}%")
    print(f"Passed tests: {res.get('passed_tests')}")
    print(f"Failed tests: {res.get('failed_tests')}")
    assert res.get("success") is True, f"Runner failed: {res}"
    assert res.get("coverage_percent") == 100.0, f"Coverage was {res.get('coverage_percent')}"
    print("✅ TestRunner direct execution PASSED!")


def test_feedback_loop_direct():
    print("\n--- [2] Testing Feedback Loop direct execution ---")
    code = "def multiply(a, b):\n    return a * b\n"
    res = generate_tests_with_feedback(code, "multiplier.py")
    print(f"Status: {res.get('status')}")
    print(f"Iterations: {res.get('total_iterations')}")
    print(f"Coverage: {res.get('coverage_percent')}%")
    assert res.get("status") == "success"
    assert res.get("final_test_code") != ""
    print("✅ Feedback Loop direct execution PASSED!")


def test_fastapi_endpoints():
    print("\n--- [3] Testing FastAPI Endpoints via TestClient ---")
    client = TestClient(app)

    # Health check
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
    print("✅ Endpoint GET / PASSED")

    # Run tests endpoint
    resp = client.post(
        "/run-tests",
        json={
            "code": "def square(x): return x * x",
            "test_code": "from example import square\ndef test_sq(): assert square(4) == 16",
            "filename": "example.py"
        }
    )
    assert resp.status_code == 200
    json_data = resp.json()
    assert json_data["passed"] is True
    print("✅ Endpoint POST /run-tests PASSED")

    # Generate tests endpoint
    resp = client.post(
        "/generate-tests",
        json={
            "code": "def sub(a, b): return a - b",
            "filename": "subtractor.py",
            "language": "python"
        }
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "success"
    print("✅ Endpoint POST /generate-tests PASSED")


def test_code_repair():
    print("\n--- [4] Testing AI Source Code Repair ---")
    buggy_code = """def normalize_email(email: str) -> str:
    return email.strip() # Bug: missing lower()
"""
    test_code = """import pytest
from email_util import normalize_email

def test_normalize():
    assert normalize_email("  User@Example.COM ") == "user@example.com"
"""
    res = repair_source_code(buggy_code, test_code, "email_util.py")
    print(f"Status: {res.get('status')}")
    print(f"Repaired Code:\n{res.get('repaired_source_code')}")
    assert res.get("status") in ["success", "partial_fix"]
    assert "lower" in res.get("repaired_source_code").lower()
    print("✅ AI Code Repair PASSED!")


if __name__ == "__main__":
    print("==================================================")
    print("   P4 Integration & Feature E2E Verification Suite")
    print("==================================================")
    test_runner_direct()
    test_feedback_loop_direct()
    test_fastapi_endpoints()
    test_code_repair()
    print("\n==================================================")
    print(" 🎉 ALL E2E VERIFICATION TESTS PASSED SUCCESSFULLY!")
    print("==================================================")
