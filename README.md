# Indian Legal Research — Phase 1 MVP

Local multi-source legal **data aggregation and search** proof of concept.

This phase answers one question: can documents from multiple sources be normalized, de-duplicated, stored with provenance, and searched through a web UI?

It is **not** a production legal AI platform. There is **no** LLM, RAG, embeddings, or chatbot.

All loaded records are **SAMPLE / TEST DATA** unless a future phase connects a verified official source.

## Prerequisites

- Python 3.11 or 3.12
- Node.js 20+
- Git

## Windows Python Setup

Python 3.12.10 is installed on the development machine at:

```text
C:\Users\prasad menon\AppData\Local\Programs\Python\Python312\python.exe
```

A new terminal may still be required before the `python` command resolves to that installation.

On Windows, `python` can remain the Microsoft Store / WindowsApps stub even after Python 3.12 is installed. That is an environment PATH / App Execution Alias issue, not an application defect.

Do not rely on a global `python` command for this project. After creating the virtual environment, use:

```text
.venv\Scripts\python.exe
```

Examples:

```bash
.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
cd backend
..\.venv\Scripts\python.exe -m app.seed --reset
..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
..\.venv\Scripts\python.exe -m pytest -q
```

## Install

```bash
git clone https://github.com/ravishori/Ai-Legal-Research-App.git
cd Ai-Legal-Research-App
git checkout feature/legal-search-mvp

# Prefer Python 3.12 if `python` is a WindowsApps stub:
#   "C:\Users\prasad menon\AppData\Local\Programs\Python\Python312\python.exe" -m venv .venv
python -m venv .venv
# Windows (preferred, avoids a WindowsApps python stub):
.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
# After activating the venv, `python` inside that shell is the project interpreter:
#   .venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate
# python -m pip install -r backend/requirements.txt
cd frontend
npm install
cd ..
```

Copy `.env.example` to `.env` only if you need to override ports or CORS.

## Initialize SQLite and seed sample data

From the `backend` directory:

```bash
cd backend
..\.venv\Scripts\python.exe -m app.seed --reset
```

This deletes `data/legal_search.db` if present, creates schema + FTS5, and loads 42 labeled sample documents.

Equivalent reset command:

```bash
cd backend
..\.venv\Scripts\python.exe -m app.seed --reset
```

The database file is local and gitignored:

```text
data/legal_search.db
```

## Run backend

```bash
cd backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

OpenAPI: http://127.0.0.1:8000/docs

## Run frontend

```bash
cd frontend
npm run dev
```

UI: http://127.0.0.1:5173

The Vite dev server binds to `127.0.0.1:5173` only (not `0.0.0.0`). The UI proxies `/api` to `http://127.0.0.1:8000`.

## Run tests

```bash
cd backend
..\.venv\Scripts\python.exe -m pytest
```

## Reset sample database

```bash
cd backend
..\.venv\Scripts\python.exe -m app.seed --reset
```

Then search again. The source of truth is schema + seed JSON + seed script, not the `.db` file.

## Add a new source adapter

1. Implement `LegalSourceAdapter` in `backend/app/ingestion/adapters/`.
3. Register it in `SourceRegistry` (`backend/app/ingestion/adapters/registry.py`).
4. Document access method and status in `docs/DATA-SOURCE-MATRIX.md`.
5. Mark status `NOT CONNECTED` until access is verified as legitimate.
6. Add tests. Do not fabricate ingestion success.

See `docs/INGESTION.md` for pipeline stages, hashing, and re-ingestion.

## Acceptance checks

1. Seed → start API + UI → search `498A` → open a document → see SAMPLE provenance.
2. Delete `data/legal_search.db` → seed again → search still works.
3. Run sample ingestion a second time → records are **skipped**, document count stays 42.

## What is not in Phase 1–2

PostgreSQL, vector search, Elasticsearch, live court/India Code ingestion, OpenAI/Gemini/Claude, RAG, authentication, SCC Online, Manupatra.
