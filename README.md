# Tool-Projekt: Automatische Unit-Test-Generierung & Agentic AI Code Repair

Zero-Shot Start → iterative Verbesserung → Web-Oberfläche → Agentische KI-Quellcode-Reparatur

---

## 👥 Team & Aufgabenverteilung

| Person | Bereich | Status & Aufgaben |
|--------|---------|-------------------|
| **P1** | Backend / Core | LLM-Integration, Prompting & Feedback-Loop (`backend/llm/`) |
| **P2** | Backend / Testing | Test-Ausführung & Coverage-Messung (`backend/testrunner/`) |
| **P3** | Frontend | Web-Oberfläche mit Streamlit (`frontend/`) |
| **P4** | Integration, Setup & Erweiterung | Integration aller Module (Backend ↔ Frontend), merge conflicts gelöst, E2E-Tests & **Agentic AI Self-Healing Code Repair** |

---

## 📁 Projektstruktur

```
tool-projekt/
├── backend/
│   ├── main.py              # FastAPI Einstiegspunkt (/generate-tests, /run-tests, /repair-code)
│   ├── verify_all.py        # E2E-Automatisierter Test- & Verifizierungs-Suite
│   ├── llm/                 # P1: Prompting, LLM-Calls, Feedback-Loop & Code Repair
│   │   ├── config.py        # Coverage-Ziele & Iterations-Limits
│   │   ├── llm_client.py    # OpenAI/SAIA Client & Markdown-Stripper
│   │   ├── prompt_builder.py# Prompts für Testgenerierung & Verbesserungen
│   │   ├── feedback_loop.py # Agentischer Iterationsloop (Generieren ↔ Testen)
│   │   └── code_repair.py   # P4 Feature: Agentische KI-Quellcode-Reparatur
│   └── testrunner/          # P2: Pytest-Ausführung & Coverage-Messung
│       └── runner.py        # Führt Tests isoliert aus, misst Abdeckung via pytest-cov
├── frontend/                # P3: Web-Oberfläche (Streamlit)
│   ├── app.py               # Hauptanwendung (Tabs: Upload, Testgenerierung, Ausführung & AI-Fix)
│   ├── agent.py             # Frontend-Anbindung an FastAPI Backend / LLM
│   ├── runner.py            # Frontend-Anbindung an Testrunner & Reparatur-Endpoint
│   └── examples/            # Beispiel-Dateien (calculator.py, order_service_buggy.py)
├── docs/
│   ├── API_CONTRACT.md      # Verbindlicher API-Vertrag für alle Endpoints
│   └── TEAM_BEITRAEGE.md    # Dokumentation der Team-Beiträge
├── requirements.txt         # Projekt-Abhängigkeiten
├── .env.example             # Konfigurationsvorlage
└── README.md
```

---

## 🚀 Setup & Ausführung

### 1. Virtuelle Umgebung anlegen & Abhängigkeiten installieren

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Windows (PowerShell):**
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Environment Variables (.env)

Kopiere `.env.example` zu `.env`:
```bash
cp .env.example .env
```
Standardmäßig verbindet sich die App mit der SAIA / OpenAI API. Falls kein Key gesetzt ist, schaltet das System automatisch in einen sicheren Offline-Mock-Modus.

---

## 🏃‍♂️ Anwendungen starten

### Backend starten (FastAPI)

```bash
# Aus dem Hauptverzeichnis:
uvicorn backend.main:app --reload --port 8000
```
- API-Dokumentation (Swagger UI): [http://localhost:8000/docs](http://localhost:8000/docs)
- Health Check: [http://localhost:8000/](http://localhost:8000/)

### Frontend starten (Streamlit Web-UI)

In einem neuen Terminal-Fenster:
```bash
streamlit run frontend/app.py
```
Die Benutzeroberfläche öffnet sich unter [http://localhost:8501](http://localhost:8501).

---

## 🧪 Verifizierung & Testen (P4 Tasks)

Führe das mitgelieferte automatische E2E-Verifizierungsskript aus:

```bash
python backend/verify_all.py
```

Das Skript prüft automatisch:
1. Isolierte Testausführung & Coverage-Messung (TestRunner)
2. Agentischen LLM Feedback-Loop (Generieren → Testen → Anpassen)
3. FastAPI Endpoints (`GET /`, `POST /run-tests`, `POST /generate-tests`)
4. ✨ Agentische Quellcode-Reparatur (`POST /repair-code`)

---

## 💡 Funktionsweise der Agentic AI & Impressive Feature

1. **Iterative Test-Generierung**: Das System generiert Zero-Shot Unit-Tests mit `pytest`. Danach führt der Backend-Runner die Tests aus. Werden Abdeckungslücken (uncovered lines) oder fehlgeschlagene Tests erkannt, baut das LLM in einer Schleife verbesserte Tests, bis das Coverage-Ziel (z. B. 80%) erreicht ist.
2. **✨ Agentic AI Self-Healing Code Repair (Erweiterung durch P4)**:
   - Wenn generierte Tests fehlschlagen, weil der hochgeladene Quellcode logische Fehler enthält (siehe Beispiel `order_service_buggy.py`), analysiert der AI Repair Agent den Pytest-Fehlerprotokoll und die Docstrings.
   - Der Agent repariert die Fehler im **Quellcode** selbst, während Methodensignaturen und Verträge erhalten bleiben.
   - Der reparierte Code wird erneut getestet und steht in der UI als `_fixed.py` zum Download bereit!
