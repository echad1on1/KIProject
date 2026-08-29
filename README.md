# AI Test Generator

An autonomous testing framework that uses AI to generate, execute, and iteratively improve pytest unit tests for Python code.

This repository includes:
- A FastAPI backend that orchestrates the LLM-driven test generation and executes pytest in an isolated temporary environment.
- A Streamlit frontend that provides a lightweight UI to upload Python files, trigger test generation, run tests, and analyze results.

Summary of improvements performed (refactor & upgrades)
- Backend endpoints now run blocking operations (LLM calls and pytest runs) in background threads using asyncio.to_thread to avoid blocking the FastAPI event loop.
- Added a demo mode: an included sample (demo/calculator.py), a deterministic mock LLM (enabled by default via USE_MOCK_LLM=true) and a "Load Demo" button in the frontend — this makes the app usable without an external API key.
- Requirements updated to use modern, compatible dependency ranges. Added Streamlit and requests to the requirements.
- Frontend UI styles improved and error handling hardened (keeps previous behavior but cleaned up flows).
- README rewritten (this file) to be clearer, include run instructions, and list contributors from the project's TeamContributions file.

Table of Contents
- How it works
- Quickstart (run locally)
- Configuration
- What changed in this refactor
- Contributors

How it works
1. Upload: upload a Python file (.py) via the frontend.
2. Generate: the backend calls the configured LLM to generate pytest tests (initial generation).
3. Execute: the backend runs the generated tests using pytest with coverage measurement in an isolated temporary directory.
4. Analyze: coverage and test results are parsed and returned to the frontend.
5. Iterate: when configured, the feedback loop asks the LLM to improve tests based on failing tests and coverage gaps until the coverage target or max iterations is reached.

Quickstart (run locally)

1) Clone the repository

```bash
git clone https://github.com/echad1on1/KIProject.git
cd KIProject || cd AITestat || cd <repository-root>
```

2) Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3) Install dependencies

```bash
pip install -r requirements.txt
```

4) Configure environment

- Copy the example env file and set your keys:

```bash
cp .env.example .env
# Edit .env and set SAIA_API_KEY and other values as needed
```

5) Start the backend

```bash
uvicorn backend.main:app --reload --port 8000
```

6) Start the frontend (in a new terminal)

```bash
streamlit run frontend/app.py
```

7) Open the UI at http://localhost:8501

Configuration
- .env settings (see .env.example):
  - SAIA_API_KEY: API key for the configured LLM service
  - MAX_ITERATIONS: maximum number of feedback loop iterations (default: 5)
  - COVERAGE_TARGET: coverage target percentage (default: 100)
  - BACKEND_PORT: backend port (default: 8000)

Testing locally
- The backend executes pytest inside a temporary directory. Ensure pytest and pytest-cov are installed in the environment used to run the backend (requirements.txt includes them).

What changed in this refactor
- Non-blocking FastAPI endpoints: generate and run endpoints now call blocking work inside asyncio.to_thread so the server can handle concurrent requests without stalling.
- Dependency upgrades: requirements.txt now specifies modern version ranges and adds missing runtime requirements for the frontend (streamlit, requests).
- README is updated with clearer run instructions and a contributors section.

Contributors (from TeamContributions)
- Developer 1 — LLM Integration & Prompting (Backend)
  - Implemented call_llm() for API communication
  - Created zero-shot prompt templates
  - Built improvement prompts with coverage feedback
  - Implemented iteration control logic
  - Files: backend/llm/llm_client.py, backend/llm/prompt_builder.py, backend/llm/config.py

- Developer 2 — Test Execution & Coverage (Backend)
  - Implemented run_tests() with temporary directories
  - Integrated pytest with coverage measurement
  - Added timeout handling for hanging tests
  - Parsed coverage reports to structured format
  - Files: backend/testrunner/runner.py, backend/testrunner/__init__.py

- Developer 3 — Feedback Loop & API (Backend)
  - Built the iterative feedback loop
  - Created FastAPI endpoints (/generate-tests, /run-tests)
  - Implemented CORS and error handling
  - Integrated all backend components
  - Files: backend/main.py, backend/llm/feedback_loop.py, backend/config.py

- Developer 4 — User Interface & Integration (Frontend)
  - Developed Streamlit UI with phased workflow
  - Connected frontend to backend API
  - Implemented results visualization (metrics, charts, bug analysis)
  - Added saved results feature with load/delete
  - Files: frontend/app.py, frontend/backend_client.py

Notes & next steps (recommended)
- If the LLM provider or API changes, update backend/llm/config.py and backend/llm/llm_client.py accordingly.
- Run a smoke test: upload a small, well-known Python module (example: a simple calculator) and generate tests to ensure pytest runs succeed.
- Consider adding automated unit/integration tests for the most important workflows.

If anything here should be changed (for example, prefer exact pinned dependency versions instead of ranges, or want actual contributor names added), reply and the README and requirements can be updated accordingly.