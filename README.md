# Tool-Projekt: Automatische Unit-Test-Generierung mit Agentic AI

Zero-Shot Start → iterative Verbesserung → Web-Oberfläche

## Team

| Person | Bereich |
|--------|---------|
| P1 | Backend / Core (LLM-Integration & Prompting) |
| P2 | Backend / Testing (Test-Ausführung & Coverage) |
| P3 | Frontend (Web-Oberfläche) |
| P4 | Integration, Setup & Erweiterung |

## Projektstruktur

```
tool-projekt/
├── backend/
│   ├── main.py          # Einstiegspunkt, FastAPI-App (P4 hat Grundgerüst gebaut)
│   ├── llm/              # P1: Prompting, LLM-Calls, Feedback-Loop
│   └── testrunner/       # P2: Testausführung, Coverage-Messung
├── frontend/              # P3: Web-Oberfläche
│   └── mocks/             # Mock-Daten zum unabhängigen Entwickeln
├── docs/
│   └── API_CONTRACT.md   # Verbindliches Format für alle Endpoints
├── requirements.txt
├── .env.example
├── .gitignore
└── .gitattributes
```

## Setup

Wichtig: Team ist gemischt (Mac + Windows) – die Befehle unterscheiden sich
an genau zwei Stellen (venv aktivieren, `python` vs. `python3`). Alles
andere ist identisch.

### 1. Repo klonen

```bash
git clone <REPO-URL>
cd tool-projekt
```

### 2. Virtuelle Umgebung anlegen

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell):**
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```
> Falls PowerShell die Ausführung blockiert: einmalig
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` ausführen.

**Windows (cmd.exe):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

Du erkennst eine aktive venv am `(venv)` vor dem Prompt.

### 3. Abhängigkeiten installieren

```bash
pip install -r requirements.txt
```

### 4. `.env` anlegen

```bash
cp .env.example .env      # macOS/Linux
copy .env.example .env    # Windows
```
Dann echten `ANTHROPIC_API_KEY` in `.env` eintragen. Diese Datei wird
**nie** committet (siehe `.gitignore`).

### 5. Backend starten

```bash
uvicorn backend.main:app --reload --port 8000
```

Prüfen: [http://localhost:8000](http://localhost:8000) sollte
`{"status": "ok", ...}` zurückgeben. Interaktive API-Doku (zum Testen ohne
Frontend) unter [http://localhost:8000/docs](http://localhost:8000/docs).

### 6. Frontend starten (sobald P3 es initialisiert hat)

```bash
cd frontend
npm install
npm run dev
```

## Wichtigste Regel für den Start

**Bevor jemand Feature-Code schreibt:** alle vier gemeinsam
`docs/API_CONTRACT.md` durchgehen und die offenen Punkte am Ende der Datei
klären. Erst danach parallel loslegen – P1 und P2 arbeiten anfangs mit
Mock-Daten der jeweils anderen Seite, P3 mit `frontend/mocks/`.

## Branching (Vorschlag)

- `main` – immer lauffähig
- `feature/p1-llm`, `feature/p2-testrunner`, `feature/p3-frontend`,
  `feature/p4-integration` – jeder arbeitet in seinem Branch, Pull Requests
  gegen `main`, mindestens eine zweite Person schaut kurz drüber.

## Nächste Schritte für P4 (dich)

1. Dieses Grundgerüst in ein neues GitHub-Repo pushen (siehe unten).
2. Die anderen drei einladen (Collaborators).
3. Gemeinsamen Call/Meeting machen: API-Contract absegnen.
4. Danach: warten bis P1/P2 einen ersten funktionierenden Kreislauf haben,
   dann Backend-Frontend-Verbindung herstellen, End-to-End testen.

### Repo erstellen und pushen

```bash
cd tool-projekt
git init
git add .
git commit -m "Initial project setup: structure, venv config, API contract draft"
git branch -M main
git remote add origin <URL-DES-LEEREN-GITHUB-REPOS>
git push -u origin main
```
