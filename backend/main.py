"""FastAPI backend for AI Test Generator."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import asyncio
import uvicorn

from backend.llm.feedback_loop import run_feedback_loop
from backend.testrunner.runner import run_tests
from backend.config import config


class GenerateRequest(BaseModel):
    source_code: str
    file_path: Optional[str] = ""


class RunRequest(BaseModel):
    source_code: str
    test_code: str


app = FastAPI(title="AI Test Generator")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    return {"status": "ok", "message": "Backend is running"}


@app.post("/generate-tests")
async def generate_tests_endpoint(request: GenerateRequest):
    """Generate tests using the AI feedback loop."""
    print(f"Generate tests request for: {request.file_path}")
    
    try:
        # run_feedback_loop may perform blocking operations (LLM calls, pytest runs)
        # so execute it in a thread to avoid blocking the FastAPI event loop.
        result = await asyncio.to_thread(
            run_feedback_loop,
            request.source_code,
            request.file_path or "unknown.py"
        )
        return result
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            "status": "error",
            "message": "Test generation failed",
            "error": str(e)
        }


@app.post("/run-tests")
async def run_tests_endpoint(request: RunRequest):
    """Run tests on the provided source code."""
    print("Run tests request")
    
    try:
        # run_tests runs pytest in a temporary directory and can be blocking.
        result = await asyncio.to_thread(
            run_tests,
            request.source_code,
            request.test_code,
            "source.py"
        )
        return result
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            "status": "failed",
            "coverage_percent": 0,
            "passed_tests": [],
            "failed_tests": [],
            "full_output": str(e),
            "error": str(e)
        }


if __name__ == "__main__":
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=config.BACKEND_PORT,
        reload=True
    )