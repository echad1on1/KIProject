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


@app.get("/")
def health_check():
    """Einfacher Health-Check, um zu prüfen ob das Backend läuft."""
    return {"status": "ok", "message": "Backend läuft."}


@app.post("/generate-tests")
def generate_tests(request: GenerateTestsRequest):
    """
    TODO(P1): hier den echten LLM-Call + Feedback-Loop einbauen
    (siehe backend/llm/).
    TODO(P2): run_tests() aus backend/testrunner/ hier einhängen.

    Gibt aktuell nur Mock-Daten zurück, damit P3 schon gegen einen
    laufenden Endpoint entwickeln kann. Format siehe docs/API_CONTRACT.md.
    """
    return {
        "status": "success",
        "final_test_code": (
            "import pytest\n"
            "from example import add\n\n"
            "def test_add():\n"
            "    assert add(2, 3) == 5\n"
        ),
        "coverage_percent": 87.5,
        "iterations": [
            {
                "iteration": 1,
                "test_code": "def test_add():\n    assert add(2, 3) == 5",
                "coverage_percent": 60.0,
                "failed_tests": [],
                "uncovered_lines": [12, 15],
            },
            {
                "iteration": 2,
                "test_code": "def test_add():\n    assert add(2, 3) == 5",
                "coverage_percent": 87.5,
                "failed_tests": [],
                "uncovered_lines": [15],
            },
        ],
        "total_iterations": 2,
    }
