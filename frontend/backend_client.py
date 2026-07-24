import os
import requests

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

GENERATE_TIMEOUT_SECONDS = 120
RUN_TIMEOUT_SECONDS = 30


class BackendUnavailableError(Exception):
    pass


def _post(path: str, payload: dict, timeout: int) -> dict:
    try:
        response = requests.post(
            f"{BACKEND_URL}{path}",
            json=payload,
            timeout=timeout,
        )
    except requests.exceptions.ConnectionError as e:
        raise BackendUnavailableError(
            f"Backend not reachable at {BACKEND_URL}"
        ) from e
    except requests.exceptions.Timeout as e:
        raise BackendUnavailableError(
            f"Request timeout after {timeout}s"
        ) from e

    if response.status_code >= 400:
        raise BackendUnavailableError(
            f"Backend error {response.status_code}: {response.text[:500]}"
        )

    return response.json()


def call_generate_tests(code: str, filename: str = "example.py") -> dict:
    return _post(
        "/generate-tests",
        {"source_code": code, "file_path": filename},
        GENERATE_TIMEOUT_SECONDS,
    )


def call_run_tests(code: str, test_code: str) -> dict:
    return _post(
        "/run-tests",
        {"source_code": code, "test_code": test_code},
        RUN_TIMEOUT_SECONDS,
    )