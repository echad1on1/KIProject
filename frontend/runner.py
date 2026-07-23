import os
import subprocess
import tempfile
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
import httpx


BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")


def run_tests(source_code: str, test_code: str, filename: str) -> dict:
    """
    Runs pytest with coverage by calling the backend API or falling back to local tempdir execution.
    """
    # 1. Try Backend API call
    try:
        response = httpx.post(
            f"{BACKEND_URL}/run-tests",
            json={"code": source_code, "test_code": test_code, "filename": filename},
            timeout=20.0
        )
        if response.status_code == 200:
            data = response.json()
            passed_count = len(data.get("passed_tests", []))
            failed_count = len(data.get("failed_tests", []))
            status = "passed" if (data.get("passed") and failed_count == 0) else "failed"

            return {
                "status": status,
                "passed": passed_count,
                "failed": failed_count,
                "error_output": "\n".join(data.get("failed_tests", [])) if status == "failed" else "",
                "coverage": int(data.get("coverage_percent", 0)),
                "full_output": data.get("raw_output", ""),
                "uncovered_lines": data.get("uncovered_lines", [])
            }
    except Exception as err:
        print(f"[Frontend Runner] Backend connection failed ({err}), running local fallback.")

    # 2. Local Fallback Execution
    with tempfile.TemporaryDirectory() as temp_dir:
        project_dir = Path(temp_dir)

        source_path = project_dir / filename
        test_path = project_dir / "test_generated.py"

        source_path.write_text(source_code, encoding="utf-8")
        test_path.write_text(test_code, encoding="utf-8")

        module_name = filename.replace(".py", "")

        command = [
            sys.executable,
            "-m",
            "pytest",
            str(test_path),
            f"--cov={module_name}",
            "--cov-report=term-missing",
            "-v"
        ]

        process = subprocess.run(
            command,
            cwd=project_dir,
            capture_output=True,
            text=True
        )

        output = process.stdout + "\n" + process.stderr

        passed = output.count(" PASSED")
        failed = output.count(" FAILED")

        coverage = extract_coverage(output)
        status = "passed" if process.returncode == 0 else "failed"

        return {
            "status": status,
            "passed": passed,
            "failed": failed,
            "error_output": output if status == "failed" else "",
            "coverage": coverage,
            "full_output": output
        }


def repair_code(source_code: str, test_code: str, filename: str) -> dict:
    """
    Calls backend /repair-code endpoint to auto-fix buggy source code.
    """
    try:
        response = httpx.post(
            f"{BACKEND_URL}/repair-code",
            json={"code": source_code, "test_code": test_code, "filename": filename},
            timeout=40.0
        )
        if response.status_code == 200:
            return response.json()
    except Exception as err:
        print(f"[Frontend Repair] Repair endpoint error: {err}")

    return {
        "status": "error",
        "message": "Backend repair endpoint unavailable.",
        "repaired_source_code": source_code,
        "source_was_repaired": False
    }


def extract_coverage(output: str) -> int:
    """
    Extracts total coverage percentage from pytest-cov output.
    """
    for line in output.splitlines():
        if line.strip().startswith("TOTAL"):
            parts = line.split()
            for part in parts:
                if part.endswith("%"):
                    try:
                        return int(part.replace("%", ""))
                    except ValueError:
                        return 0
    return 0