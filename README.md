# AI Test Generator

An autonomous testing framework that uses AI to generate, execute, and iteratively improve unit tests for Python code.

## How It Works

### The Feedback Loop

1. **Upload**: User uploads a Python file
2. **Generate**: AI (LLM) generates pytest tests for the code
3. **Execute**: Tests run with coverage measurement
4. **Analyze**: Coverage reports identify gaps and bugs
5. **Iterate**: AI improves tests based on feedback
6. **Repeat**: Process continues until coverage target is met or max iterations reached


### Components

#### Backend (FastAPI)
- **LLM Integration**: Calls the AI model to generate/improve tests
- **Test Runner**: Executes pytest with coverage measurement
- **Feedback Loop**: Iteratively improves tests based on results

#### Frontend (Streamlit)
- **Upload**: File selection and code preview
- **Generate**: Triggers test generation with progress display
- **Analyze**: Shows results, coverage, and iteration history

## Setup

### Prerequisites
- Python 3.9+
- API key for the LLM service

### Installation

1. Clone the repository
```bash
git clone <https://github.com/echad1on1/KIProject.git>
cd tool-projekt

    Create virtual environment

bash

python3 -m venv myenv
source myenv/bin/activate  # On Windows: myenv\Scripts\activate

    Install dependencies

bash

pip install -r requirements.txt

    Configure environment

bash

cp .env.example .env
# Edit .env and add your SAIA_API_KEY

Running the Application

    Start the backend server

bash

source myenv/bin/activate
uvicorn backend.main:app --reload --port 8000

    Start the frontend (in a new terminal)

bash

cd frontend
streamlit run app.py

    Open browser at http://localhost:8501

Usage
1. Upload

    Click "Choose a Python file" and select a .py file

    The code preview will appear

2. Generate Tests

    Click "Generate Tests"

    The AI will create pytest tests

    Progress shows coverage and iteration count

3. Analyze Results

    Click "Run Tests" to execute the generated tests

    View:

        Metrics: Coverage, pass/fail counts

        Coverage Progress: Chart showing improvement

        Iteration Analysis: Each iteration's tests

        Quality Gates: Pass/fail criteria

        Bug Analysis: Categorized bugs with suggestions

4. Saved Results

    All test runs are saved automatically

    Click on any saved result to reload and analyze

Configuration
.env File
env

SAIA_API_KEY=your-api-key-here
MAX_ITERATIONS=5
COVERAGE_TARGET=100
BACKEND_PORT=8000

Testing Logic
Iteration Logic

    Initial Generation: LLM creates tests from scratch

    Coverage Check: Run tests with pytest-cov

    Improvement Prompt: LLM sees coverage report and failed tests

    Validation: New tests must improve coverage or be rejected

    Termination: Stop when target reached, plateau detected, or max iterations