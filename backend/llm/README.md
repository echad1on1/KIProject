# P1 – LLM-Integration & Prompting

Hier baust du:
- `call_llm(prompt: str) -> str` – Anthropic-API-Call
- Zero-Shot-Prompt-Template für Testgenerierung
- `improve_tests(code, tests, coverage_report, failed_tests)` – Feedback-Loop
- Iterationssteuerung (max. 3–5 Durchläufe oder Coverage-Ziel erreicht)

Der API-Key liegt in `.env` (siehe `.env.example` im Projekt-Root),
lokal laden z. B. mit `python-dotenv`.

Erwartetes Response-Format: siehe `docs/API_CONTRACT.md` im Projekt-Root.
