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

from backend.llm.feedback_loop import generate_tests_with_feedback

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
    Generates unit tests using the LLM feedback loop.
    P2: Test execution and coverage measurement will be added later.
    """
    result = generate_tests_with_feedback(request.code)

    return result