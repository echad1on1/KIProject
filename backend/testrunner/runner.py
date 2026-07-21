# backend/testrunner/runner.py
import os
import subprocess
import sys
import tempfile
import json


def run_tests(code: str, test_code: str) -> dict:
    result = {
        "success": False,
        "coverage_percent": 0.0,
        "uncovered_lines": [],
        "failed_tests": [],
        "passed_tests": [],
        "timeout_expired": False,
        "syntax_errors": None,
        "error": None
    }


    try:
        compile(code, "source_code.py", "exec")
    except SyntaxError as e:
        result["syntax_errors"] = {
            "file": "source_code.py",
            "message": e.msg,
            "line_number": e.lineno,
            "text": e.text.strip() if e.text else ""
        }
        result["error"] = "SyntaxError found in source code."
        return result

    try:
        compile(test_code, "test_source_code.py", "exec")
    except SyntaxError as e:
        result["syntax_errors"] = {
            "file": "test_source_code.py",
            "message": e.msg,
            "line_number": e.lineno,
            "text": e.text.strip() if e.text else ""
        }
        result["error"] = "SyntaxError found in test code."
        return result


    with tempfile.TemporaryDirectory() as tmpdir:
        code_file_name = "source_code.py"
        code_file_path = os.path.join(tmpdir, code_file_name)
        test_file_path = os.path.join(tmpdir, "test_source_code.py")

        with open(code_file_path, "w", encoding="utf-8") as f:
            f.write(code)

        with open(test_file_path, "w", encoding="utf-8") as f:
            f.write(test_code)

        env = os.environ.copy()
        env["PYTHONPATH"] = tmpdir + os.pathsep + env.get("PYTHONPATH", "")

        cmd = [
            sys.executable, "-m", "pytest",
            f"--cov={code_file_name.replace('.py', '')}",
            "--cov-report=json",
            "--json-report",
            f"--json-report-file=report.json",
            test_file_path
        ]

        try:
            process = subprocess.run(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                text=True, cwd=tmpdir, env=env, timeout=5
            )

            result["success"] = (process.returncode == 0)


            coverage_json_path = os.path.join(tmpdir, "coverage.json")
            if os.path.exists(coverage_json_path):
                with open(coverage_json_path, "r", encoding="utf-8") as f:
                    cov_data = json.load(f)
                    result["coverage_percent"] = cov_data.get("totals", {}).get("percent_covered", 0.0)

                    files_dict = cov_data.get("files", {})
                    for file_path, file_info in files_dict.items():
                        if file_path.endswith(code_file_name):
                            result["uncovered_lines"] = file_info.get("missing_lines", [])
                            break

            report_json_path = os.path.join(tmpdir, "report.json")
            if os.path.exists(report_json_path):
                with open(report_json_path, "r", encoding="utf-8") as f:
                    report_data = json.load(f)
                    for test in report_data.get("tests", []):
                        test_node_id = test.get("nodeid", "")
                        test_name = test_node_id.split("::")[-1] if "::" in test_node_id else test_node_id
                        outcome = test.get("outcome")

                        if outcome == "passed":
                            result["passed_tests"].append(test_name)
                        elif outcome == "failed":
                            result["failed_tests"].append(test_name)

        except subprocess.TimeoutExpired:
            result["timeout_expired"] = True
            result["error"] = "TimeoutExpired: Infinite loop suspected."
        except Exception as e:
            result["error"] = str(e)

    return result