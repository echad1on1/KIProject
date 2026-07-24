# API Contract - AI Test Generator

## Base URL
http://localhost:8000

## Endpoints

### 1. Health Check
GET /health

Response:
{
  "status": "ok",
  "message": "Backend is running"
}

---

### 2. Generate Tests (with Feedback Loop)
POST /generate-tests

Request Body:
{
  "source_code": "def add(a, b): return a + b",
  "file_path": "calculator.py"
}

Response (Success):
{
  "status": "success",
  "final_test_code": "import pytest\nfrom calculator import *\n\ndef test_add():\n    assert add(2, 3) == 5",
  "coverage_percent": 100.0,
  "total_iterations": 2,
  "iterations": [
    {
      "iteration": 1,
      "test_code": "...",
      "coverage_percent": 66.7,
      "passed_tests": ["test_add"],
      "failed_tests": ["test_subtract"],
      "coverage_report": "..."
    },
    {
      "iteration": 2,
      "test_code": "...",
      "coverage_percent": 100.0,
      "passed_tests": ["test_add", "test_subtract"],
      "failed_tests": [],
      "coverage_report": "..."
    }
  ],
  "message": "Target coverage 100.0% achieved",
  "error": null
}

Response (Partial):
{
  "status": "partial",
  "final_test_code": "...",
  "coverage_percent": 75.0,
  "total_iterations": 3,
  "iterations": [...],
  "message": "Reached 75.0% coverage after 3 iterations",
  "error": null
}

Response (Error):
{
  "status": "error",
  "final_test_code": "",
  "coverage_percent": 0,
  "total_iterations": 0,
  "iterations": [],
  "message": "Test generation failed",
  "error": "API key missing"
}

---

### 3. Run Tests
POST /run-tests

Request Body:
{
  "source_code": "def add(a, b): return a + b",
  "test_code": "import pytest\nfrom source import *\n\ndef test_add():\n    assert add(2, 3) == 5"
}

Response (Success):
{
  "status": "passed",
  "coverage_percent": 100.0,
  "passed_tests": ["test_add"],
  "failed_tests": [],
  "full_output": "collected 1 item ... PASSED",
  "error": null
}

Response (Tests Failed):
{
  "status": "failed",
  "coverage_percent": 50.0,
  "passed_tests": ["test_add"],
  "failed_tests": ["test_subtract"],
  "full_output": "... FAILED ...",
  "error": "Tests failed"
}

Response (Syntax Error):
{
  "status": "failed",
  "coverage_percent": 0,
  "passed_tests": [],
  "failed_tests": [],
  "full_output": "... SyntaxError ...",
  "error": "Syntax error in test code"
}

Response (Timeout):
{
  "status": "failed",
  "coverage_percent": 0,
  "passed_tests": [],
  "failed_tests": [],
  "full_output": "Test execution timed out",
  "error": "Timeout expired"
}

---

### 4. Root Endpoint
GET /

Response:
{
  "message": "AI Test Generator API",
  "version": "1.0.0",
  "endpoints": {
    "health": "/health",
    "generate_tests": "/generate-tests",
    "run_tests": "/run-tests"
  }
}

---

## Error Handling

All endpoints may return:

200 - Success (check status field for actual result)
422 - Validation error (invalid request format)
500 - Internal server error
503 - Service unavailable (LLM API down)
408 - Request timeout

Validation Error Response (422):
{
  "detail": [
    {
      "type": "missing",
      "loc": ["body", "source_code"],
      "msg": "Field required",
      "input": {}
    }
  ]
}

---

## Example Usage

### Using curl

Health Check:
curl http://localhost:8000/health

Generate Tests:
curl -X POST http://localhost:8000/generate-tests \
  -H "Content-Type: application/json" \
  -d '{"source_code": "def add(a, b): return a + b", "file_path": "calculator.py"}'

Run Tests:
curl -X POST http://localhost:8000/run-tests \
  -H "Content-Type: application/json" \
  -d '{"source_code": "def add(a, b): return a + b", "test_code": "import pytest\nfrom source import *\n\ndef test_add():\n    assert add(2, 3) == 5"}'

### Using Python

import requests

response = requests.post(
    "http://localhost:8000/generate-tests",
    json={
        "source_code": "def add(a, b): return a + b",
        "file_path": "calculator.py"
    }
)
print(response.json())

---

## Environment Variables

SAIA_API_KEY - API key for the LLM service (required)
MAX_ITERATIONS - Maximum feedback loop iterations (default: 5)
COVERAGE_TARGET - Target coverage percentage (default: 100)
BACKEND_PORT - Port for the backend server (default: 8000)

---

## Development Notes

1. CORS: The backend allows requests from all origins for development
2. Timeouts: Test execution: 30 seconds, Test generation: 120 seconds
3. Temporary Files: Test runs are executed in temporary directories
4. Logging: The backend logs all requests and errors to the console