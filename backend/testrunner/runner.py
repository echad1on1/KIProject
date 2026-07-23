# backend/testrunner/runner.py
import os
import subprocess
import sys
import tempfile
import json
import xml.etree.ElementTree as ET


def run_tests(code: str, test_code: str, filename: str = "source_code.py") -> dict:
    result = {
        "success": False,
        "coverage_percent": 0.0,
        "uncovered_lines": [],
        "failed_tests": [],
        "passed_tests": [],
        "timeout_expired": False,
        "syntax_errors": None,
        "error": None,
        "raw_output": ""
    }

    # Ensure valid module name
    if not filename.endswith(".py"):
        filename += ".py"
    module_name = filename[:-3]

    # Syntax check source code
    try:
        compile(code, filename, "exec")
    except SyntaxError as e:
        result["syntax_errors"] = {
            "file": filename,
            "message": e.msg,
            "line_number": e.lineno,
            "text": e.text.strip() if e.text else ""
        }
        result["error"] = f"SyntaxError in source code ({filename}): {e.msg}"
        return result

    # Syntax check test code
    try:
        compile(test_code, "test_source_code.py", "exec")
    except SyntaxError as e:
        result["syntax_errors"] = {
            "file": "test_source_code.py",
            "message": e.msg,
            "line_number": e.lineno,
            "text": e.text.strip() if e.text else ""
        }
        result["error"] = f"SyntaxError in test code: {e.msg}"
        return result

    with tempfile.TemporaryDirectory() as tmpdir:
        code_file_path = os.path.join(tmpdir, filename)
        test_file_path = os.path.join(tmpdir, "test_source_code.py")
        junit_xml_path = os.path.join(tmpdir, "report.xml")

        with open(code_file_path, "w", encoding="utf-8") as f:
            f.write(code)

        with open(test_file_path, "w", encoding="utf-8") as f:
            f.write(test_code)

        env = os.environ.copy()
        env["PYTHONPATH"] = tmpdir + os.pathsep + env.get("PYTHONPATH", "")

        cmd = [
            sys.executable, "-m", "pytest",
            f"--cov={module_name}",
            "--cov-report=json",
            f"--junitxml={junit_xml_path}",
            "-v",
            test_file_path
        ]

        try:
            process = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                cwd=tmpdir,
                env=env,
                timeout=10
            )

            result["raw_output"] = process.stdout + "\n" + process.stderr
            result["success"] = (process.returncode == 0)

            # Parse junit report XML for passed/failed tests
            if os.path.exists(junit_xml_path):
                try:
                    tree = ET.parse(junit_xml_path)
                    root = tree.getroot()
                    for testcase in root.iter("testcase"):
                        name = testcase.get("name", "unknown")
                        # check if failure or error element exists inside testcase
                        failure = testcase.find("failure")
                        error = testcase.find("error")
                        if failure is not None or error is not None:
                            fail_msg = ""
                            if failure is not None:
                                fail_msg = failure.get("message", failure.text or "")
                            elif error is not None:
                                fail_msg = error.get("message", error.text or "")
                            result["failed_tests"].append(f"{name}: {fail_msg.strip()}")
                        else:
                            result["passed_tests"].append(name)
                except Exception as xml_err:
                    print(f"Error parsing junit xml: {xml_err}")

            # Parse coverage json
            coverage_json_path = os.path.join(tmpdir, "coverage.json")
            if os.path.exists(coverage_json_path):
                try:
                    with open(coverage_json_path, "r", encoding="utf-8") as f:
                        cov_data = json.load(f)
                        result["coverage_percent"] = round(
                            cov_data.get("totals", {}).get("percent_covered", 0.0), 2
                        )
                        files_dict = cov_data.get("files", {})
                        for f_path, f_info in files_dict.items():
                            if f_path.endswith(filename) or filename in f_path:
                                result["uncovered_lines"] = f_info.get("missing_lines", [])
                                break
                except Exception as cov_err:
                    print(f"Error parsing coverage json: {cov_err}")

        except subprocess.TimeoutExpired:
            result["timeout_expired"] = True
            result["error"] = "TimeoutExpired: Test execution took longer than 10 seconds."
        except Exception as e:
            result["error"] = str(e)

    return result