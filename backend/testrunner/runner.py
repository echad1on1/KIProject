"""Test execution and coverage measurement."""

import subprocess
import tempfile
import sys
import re
from pathlib import Path


def run_tests(source_code: str, test_code: str, filename: str) -> dict:
    """
    Saves the uploaded source code and generated pytest code into a temporary folder,
    runs pytest with coverage, and returns the results.
    """

    with tempfile.TemporaryDirectory() as temp_dir:
        project_dir = Path(temp_dir)

        # Get module name without .py extension
        module_name = filename.replace(".py", "")
        
        # Write source file with the correct name
        source_path = project_dir / filename
        source_path.write_text(source_code, encoding="utf-8")
        
        # Create __init__.py to make it a proper package
        init_path = project_dir / "__init__.py"
        init_path.write_text("", encoding="utf-8")

        # Fix the test code imports
        fixed_test_code = fix_imports(test_code, module_name)
        
        test_path = project_dir / "test_generated.py"
        test_path.write_text(fixed_test_code, encoding="utf-8")

        # Build the command
        command = [
            sys.executable,
            "-m",
            "pytest",
            str(test_path),
            f"--cov={module_name}",
            "--cov-report=term-missing",
            "-v",
            "--tb=short"
        ]

        process = subprocess.run(
            command,
            cwd=project_dir,
            capture_output=True,
            text=True
        )

        output = process.stdout + "\n" + process.stderr
        
        # Extract coverage
        coverage = extract_coverage(output)
        
        # Extract passed and failed tests
        passed_tests, failed_tests = extract_test_results(output)
        
        status = "passed" if process.returncode == 0 else "failed"

        return {
            "status": status,
            "passed_tests": passed_tests,
            "failed_tests": failed_tests,
            "coverage_percent": coverage,
            "full_output": output,
            "error": None if process.returncode == 0 else "Tests failed",
            "syntax_errors": None
        }


def fix_imports(test_code: str, module_name: str) -> str:
    """Fix import statements in the test code."""
    lines = test_code.split('\n')
    cleaned_lines = []
    
    for line in lines:
        stripped = line.strip()
        # Skip any import lines that try to import the source module
        if stripped.startswith('from') and 'import' in stripped:
            if module_name in stripped or 'source' in stripped or 'calculator' in stripped or 'cal' in stripped:
                continue
        if stripped.startswith('import') and not stripped.startswith('import pytest'):
            if module_name in stripped or 'source' in stripped or 'calculator' in stripped or 'cal' in stripped:
                continue
        cleaned_lines.append(line)
    
    # Remove empty lines at start
    while cleaned_lines and cleaned_lines[0].strip() == '':
        cleaned_lines.pop(0)
    
    # Add correct import
    import_line = f"from {module_name} import *"
    
    # Insert after any existing imports
    insert_pos = 0
    for i, line in enumerate(cleaned_lines):
        if line.strip().startswith('import') or line.strip().startswith('from'):
            insert_pos = i + 1
    
    cleaned_lines.insert(insert_pos, import_line)
    cleaned_lines.insert(insert_pos, '')
    
    result = '\n'.join(cleaned_lines)
    result = re.sub(r'\n\s*\n\s*\n', '\n\n', result)
    
    return result


def extract_coverage(output: str) -> float:
    """Extracts total coverage percentage from pytest-cov output."""
    for line in output.splitlines():
        if line.strip().startswith("TOTAL"):
            parts = line.split()
            for part in parts:
                if part.endswith("%"):
                    try:
                        return float(part.replace("%", ""))
                    except ValueError:
                        pass
    
    match = re.search(r'coverage[:=]\s*(\d+\.?\d*)%', output, re.IGNORECASE)
    if match:
        return float(match.group(1))
    
    return 0.0


def extract_test_results(output: str) -> tuple:
    """
    Extract passed and failed test names from pytest output.
    Returns (passed_tests, failed_tests)
    """
    passed_tests = []
    failed_tests = []
    
    lines = output.split('\n')
    
    # Method 1: Look for test lines with ::test_name PASSED/FAILED
    for line in lines:
        match = re.search(r'::(test_\w+)\s+(PASSED|FAILED)', line)
        if match:
            test_name = match.group(1)
            result = match.group(2)
            if result == 'PASSED':
                if test_name not in passed_tests:
                    passed_tests.append(test_name)
            else:
                if test_name not in failed_tests:
                    failed_tests.append(test_name)
            continue
        
        # Pattern: just test_name PASSED or FAILED
        match = re.search(r'(test_\w+)\s+(PASSED|FAILED)', line)
        if match:
            test_name = match.group(1)
            result = match.group(2)
            if result == 'PASSED':
                if test_name not in passed_tests:
                    passed_tests.append(test_name)
            else:
                if test_name not in failed_tests:
                    failed_tests.append(test_name)
            continue
    
    # Method 2: If no tests found, look for the summary
    if not passed_tests and not failed_tests:
        summary_match = re.search(r'=+\s+(\d+)\s+passed,\s+(\d+)\s+failed', output)
        if summary_match:
            passed_count = int(summary_match.group(1))
            failed_count = int(summary_match.group(2))
            
            test_names = re.findall(r'test_\w+', output)
            unique_tests = list(dict.fromkeys(test_names))
            
            if passed_count > 0 and unique_tests:
                for i in range(min(passed_count, len(unique_tests))):
                    if i < len(unique_tests) and unique_tests[i] not in passed_tests:
                        passed_tests.append(unique_tests[i])
            
            if failed_count > 0 and unique_tests:
                for i in range(len(unique_tests) - failed_count, len(unique_tests)):
                    if i >= 0 and i < len(unique_tests) and unique_tests[i] not in failed_tests:
                        if unique_tests[i] not in passed_tests:
                            failed_tests.append(unique_tests[i])
            
            if not passed_tests and passed_count > 0:
                for i in range(passed_count):
                    passed_tests.append(f"test_{i+1}")
            
            if not failed_tests and failed_count > 0:
                for i in range(failed_count):
                    failed_tests.append(f"test_{i+1}")
    
    # Method 3: Look for the test header
    if not passed_tests and not failed_tests:
        test_lines = [line for line in lines if 'test_' in line and ('PASSED' in line or 'FAILED' in line)]
        for line in test_lines:
            match = re.search(r'test_\w+', line)
            if match:
                test_name = match.group(0)
                if 'PASSED' in line and test_name not in passed_tests:
                    passed_tests.append(test_name)
                elif 'FAILED' in line and test_name not in failed_tests:
                    failed_tests.append(test_name)
    
    return passed_tests, failed_tests