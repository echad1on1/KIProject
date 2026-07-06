# API-Contract (Entwurf – bitte mit P1, P2, P3 gemeinsam absegnen)

Dieses Dokument ist die "Wahrheit", an die sich alle halten, damit P1/P2/P3
parallel mit Mock-Daten arbeiten können, ohne aufeinander zu warten.

---

## 1. `POST /generate-tests`

Nimmt Quellcode entgegen, lässt P1 per LLM Tests generieren, lässt P2 sie
ausführen, iteriert bis Coverage-Ziel erreicht oder max. Durchläufe erreicht.

### Request (Frontend → Backend, von P3 gebaut)

```json
{
  "code": "def add(a, b):\n    return a + b",
  "filename": "example.py",
  "language": "python"
}
```

### Response (Backend → Frontend)

```json
{
  "status": "success",
  "final_test_code": "import pytest\nfrom example import add\n\ndef test_add():\n    assert add(2, 3) == 5",
  "coverage_percent": 87.5,
  "iterations": [
    {
      "iteration": 1,
      "test_code": "...",
      "coverage_percent": 60.0,
      "failed_tests": ["test_add_negative"],
      "uncovered_lines": [12, 15]
    },
    {
      "iteration": 2,
      "test_code": "...",
      "coverage_percent": 87.5,
      "failed_tests": [],
      "uncovered_lines": [15]
    }
  ],
  "total_iterations": 2
}
```

### Fehlerfall

```json
{
  "status": "error",
  "error_type": "syntax_error",
  "message": "Der eingereichte Code enthält einen Syntaxfehler in Zeile 4."
}
```

`error_type` mögliche Werte: `"syntax_error"`, `"timeout"`, `"llm_error"`, `"unknown"`.

---

## 2. `POST /run-tests` (intern, P1 ↔ P2, ggf. auch von außen testbar)

Schnittstelle, über die P1s generierter Testcode an P2s Ausführungs-Modul geht.

### Request

```json
{
  "source_code": "def add(a, b):\n    return a + b",
  "test_code": "import pytest\nfrom example import add\n\ndef test_add():\n    assert add(2, 3) == 5"
}
```

### Response

```json
{
  "passed": true,
  "coverage_percent": 87.5,
  "uncovered_lines": [15],
  "failed_tests": [],
  "errors": []
}
```

Bei Timeout (hängender Test):

```json
{
  "passed": false,
  "coverage_percent": 0.0,
  "uncovered_lines": [],
  "failed_tests": [],
  "errors": ["TimeoutError: Ausführung nach 10s abgebrochen"]
}
```

---

## 3. Mock-Daten für P3 (Frontend, solange Backend nicht fertig ist)

P3 kann `frontend/mocks/generate-tests.mock.json` (siehe frontend-Ordner)
nutzen, um die UI zu bauen, ohne auf P1/P2 zu warten. Struktur ist identisch
zur echten Response oben.

---

## 4. Offene Punkte (bitte in Kickoff-Meeting klären)

- [ ] Timeout-Dauer für Testausführung festlegen (Vorschlag: 10 Sekunden)
- [ ] Coverage-Ziel bestätigen (Vorschlag: 80 %)
- [ ] Max. Iterationen bestätigen (Vorschlag: 5)
- [ ] Unterstützte Sprachen: nur Python, oder auch andere? (Vorschlag: erstmal nur Python)
- [ ] Wer prüft Syntaxfehler vor dem LLM-Call: Backend (P1) oder schon Frontend (P3)?
