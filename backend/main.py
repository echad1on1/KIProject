"""
Einstiegspunkt des Backends.

P1 arbeitet in backend/llm/          -> Prompting, LLM-Calls, Feedback-Loop
P2 arbeitet in backend/testrunner/   -> Testausführung, Coverage-Messung
P4 (hier) stellt das Grundgerüst, verbindet später beide Module.

Start lokal:
    uvicorn backend.main:app --reload --port 8000

Danach erreichbar unter http://localhost:8000
Swagger-UI (zum Testen ohne Frontend) unter http://localhost:8000/docs
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
<<<<<<< HEAD
from backend.testrunner.runner import run_tests
=======

from backend.llm.feedback_loop import generate_tests_with_feedback

>>>>>>> 01b67ac3e8307197b16dbe18871075cef5a2d0f0
app = FastAPI(title="Unit-Test-Generator API")

# CORS: erlaubt dem Frontend (P3, läuft meist auf localhost:5173 bei Vite
# oder localhost:3000 bei React) Anfragen an dieses Backend zu stellen.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class GenerateTestsRequest(BaseModel):
    code: str
    filename: str = "example.py"
    language: str = "python"
class RunTestsRequest(BaseModel):
    code: str
    test_code: str


@app.get("/")
def health_check():
    """Einfacher Health-Check, um zu prüfen ob das Backend läuft."""
    return {"status": "ok", "message": "Backend läuft."}


@app.post("/run-tests")
def run_custom_tests(request: RunTestsRequest):

    test_results = run_tests(request.code, request.test_code)

    return test_results


@app.post("/generate-tests")
def generate_tests(request: GenerateTestsRequest):
    """
<<<<<<< HEAD
    TODO(P1): hier den echten LLM-Call + Feedback-Loop einbauen
    (siehe backend/llm/).

    Gibt aktuell nur Mock-Daten zurück, damit P3 schon gegen einen
    laufenden Endpoint entwickeln kann. Format siehe docs/API_CONTRACT.md.
    """
    mock_llm_generated_test = """
    import source_code

    def test_example_success()
        assert True
    """

    test_results = run_tests(request.code, mock_llm_generated_test)

    if test_results["syntax_errors"]:
        return {
            "status": "syntax_error",
            "error_details": test_results["syntax_errors"],
            "message": "Der generierte Code enthält Syntaxfehler."
        }

    if test_results["timeout_expired"]:
        return {
            "status": "timeout",
            "message": "Die Testausführung ist in ein Timeout gelaufen."
        }

    return {
        "status": "success",
        "final_test_code": mock_llm_generated_test,
        "coverage_percent": test_results["coverage_percent"],
        "iterations": [
            {
                "iteration": 1,
                "test_code": mock_llm_generated_test,
                "coverage_percent": test_results["coverage_percent"],
                "failed_tests": test_results["failed_tests"],
                "uncovered_lines": test_results["uncovered_lines"],
            }
        ],
        "total_iterations": 1,
    }
=======
    Generates unit tests using the LLM feedback loop.
    P2: Test execution and coverage measurement will be added later.
    """
    result = generate_tests_with_feedback(request.code)

    return result
>>>>>>> 01b67ac3e8307197b16dbe18871075cef5a2d0f0
