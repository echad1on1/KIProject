"""Configuration management."""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SAIA_API_KEY = os.getenv("SAIA_API_KEY", "")
    MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", 5))
    COVERAGE_TARGET = float(os.getenv("COVERAGE_TARGET", 100.0))
    BACKEND_PORT = int(os.getenv("BACKEND_PORT", 8000))
    # Demo / mock LLM mode: when true, backend uses a deterministic mock LLM for testing/demo
    USE_MOCK_LLM = os.getenv("USE_MOCK_LLM", "true").lower() in ("1", "true", "yes")


config = Config()