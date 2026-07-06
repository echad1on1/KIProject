# P2 – Test-Ausführung & Coverage

Hier baust du:
- `run_tests(code: str, test_code: str) -> dict` – schreibt beides in ein
  temporäres Verzeichnis, führt `pytest --cov` per `subprocess` aus, sammelt
  Ergebnis ein
- Coverage-Report via `coverage.py`, umgewandelt in strukturiertes JSON
  (Coverage-%, nicht abgedeckte Zeilen, fehlgeschlagene Tests)
- Fehlerbehandlung: Timeout für hängende Tests, sauberes Abfangen von
  Syntaxfehlern

Erwartetes Ein-/Ausgabeformat: siehe `docs/API_CONTRACT.md` im Projekt-Root
(Abschnitt `POST /run-tests`).

Hinweis: temporäre Testläufe bitte in `tmp/` schreiben – dieser Unterordner
ist schon in `.gitignore` ausgeschlossen.
