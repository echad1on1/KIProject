import subprocess
import tempfile
import sys
from pathlib import Path


def run_tests(source_code: str, test_code: str, filename: str) -> dict:
    """
    Saves the uploaded source code and generated pytest code into a temporary folder,
    runs pytest with coverage, and returns the results.
    """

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
            "-q"
        ]

        process = subprocess.run(
            command,
            cwd=project_dir,
            capture_output=True,
            text=True
        )

        output = process.stdout + "\n" + process.stderr

        passed = output.count(" passed")
        failed = output.count(" failed")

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