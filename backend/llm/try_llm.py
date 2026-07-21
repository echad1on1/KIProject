from backend.llm.llm_client import call_llm

response = call_llm(
    """
    Generate pytest tests for:

    def add(a, b):
        return a + b
    """
)

print(response)