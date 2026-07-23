"""
Einstiegspunkt des Backends - P4 (Integration, Setup & Erweiterung)

Stellt FastAPI-Endpoints für:
1. /generate-tests -> Generiert pytest Unit-Tests mit LLM Feedback-Loop (P1 + P2)
2. /run-tests      -> Führt Tests aus und liefert Coverage & Ausführungsergebnisse (P2)
3. /repair-code    -> Impressive Feature: Agentische KI-Quellcode-Reparatur bei fehlgeschlagenen Tests (P4)

Start lokal:
    uvicorn backend.main:app --reload --port 8000
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.testrunner.runner import run_tests
from backend.llm.feedback_loop import generate_tests_with_feedback
from backend.llm.code_repair import repair_source_code

app = FastAPI(
    title="Unit-Test-Generator & Agentic Repair API",
    description="Backend API für automatische Unit-Test-Generierung, Coverage-Messung und KI-Code-Reparatur",
    version="1.0.0"
)

# CORS: erlaubt dem Frontend (Streamlit / Vite / React) Anfragen an dieses Backend zu stellen.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class GenerateTestsRequest(BaseModel):
    code: str = Field(..., description="Python source code to generate unit tests for")
    filename: str = Field("example.py", description="Name of the source code file")
    language: str = Field("python", description="Programming language (default: python)")


class RunTestsRequest(BaseModel):
    code: str = Field(..., description="Python source code")
    test_code: str = Field(..., description="pytest unit tests code to execute")
    filename: str = Field("example.py", description="Name of the source code file")


class RepairCodeRequest(BaseModel):
    code: str = Field(..., description="Buggy Python source code")
    test_code: str = Field(..., description="pytest unit test code")
    filename: str = Field("example.py", description="Name of the source code file")


@app.get("/")
def health_check():
    """Einfacher Health-Check, um zu prüfen ob das Backend läuft."""
    return {"status": "ok", "message": "Backend läuft einwandfrei."}


@app.post("/run-tests")
def run_custom_tests(request: RunTestsRequest):
    """
    Führt vorgegebene oder generierte Unit-Tests gegen den Quellcode aus
    und gibt Testergebnisse sowie Abdeckung (Coverage) zurück.
    """
    test_results = run_tests(request.code, request.test_code, request.filename)

    if test_results.get("syntax_errors"):
        return {
            "status": "error",
            "error_type": "syntax_error",
            "message": test_results["error"],
            "syntax_errors": test_results["syntax_errors"],
            "passed": False,
            "coverage_percent": 0.0,
            "failed_tests": [],
            "uncovered_lines": []
        }

    if test_results.get("timeout_expired"):
        return {
            "status": "error",
            "error_type": "timeout",
            "message": "Testausführung in Timeout gelaufen.",
            "passed": False,
            "coverage_percent": 0.0,
            "failed_tests": [],
            "uncovered_lines": []
        }

    return {
        "status": "success",
        "passed": test_results.get("success", False),
        "coverage_percent": test_results.get("coverage_percent", 0.0),
        "uncovered_lines": test_results.get("uncovered_lines", []),
        "failed_tests": test_results.get("failed_tests", []),
        "passed_tests": test_results.get("passed_tests", []),
        "raw_output": test_results.get("raw_output", "")
    }


@app.post("/generate-tests")
def generate_tests(request: GenerateTestsRequest):
    """
    Generiert pytest Unit-Tests unter Verwendung des agentischen Feedback-Loops (P1 + P2).
    Iteriert bis Coverage-Ziel erreicht oder max. Iterationen erreicht sind.
    """
    try:
        result = generate_tests_with_feedback(request.code, request.filename)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/repair-code")
def repair_code(request: RepairCodeRequest):
    """
    Erweitertes Feature (P4): Analysiert fehlgeschlagene Tests und repariert automatisch
    den fehlerhaften Quellcode, sodass alle Tests bestehen.
    """
    try:
        result = repair_source_code(request.code, request.test_code, request.filename)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
